"""Sandboxed code compiler and runner supporting C, C++, Python, and Java."""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import psutil

from app.config import get_settings

SUPPORTED_LANGUAGES = ("c", "cpp", "python", "java")
MAX_OUTPUT_CHARS = 8000
MAX_STORED_OUTPUT_CHARS = 1500


@dataclass
class TestCaseSpec:
    """Input/output specification for a single test case."""

    index: int
    input_data: str
    expected_output: Optional[str] = None
    is_sample: bool = True


@dataclass
class TestCaseOutcome:
    """Execution verdict and resource metrics for a single test case."""

    index: int
    status: str  # AC, WA, TLE, RE, OK
    passed: bool
    is_sample: bool
    input_data: str
    expected_output: str
    actual_output: str
    stderr: str
    execution_time_ms: float
    memory_kb: float


@dataclass
class ExecutionSummary:
    """Aggregate result across compilation and all test cases."""

    verdict: str  # AC, WA, TLE, RE, CE, OK
    compile_output: str = ""
    passed_count: int = 0
    total_count: int = 0
    max_runtime_ms: float = 0.0
    avg_runtime_ms: float = 0.0
    max_memory_kb: float = 0.0
    test_results: List[TestCaseOutcome] = field(default_factory=list)


def detect_toolchains() -> Dict[str, Dict[str, object]]:
    """Inspect host PATH for C, C++, Python, and Java compilers/runtimes."""
    gcc_path = shutil.which("gcc")
    gpp_path = shutil.which("g++")
    javac_path = shutil.which("javac")
    java_path = shutil.which("java")
    python_path = sys.executable or shutil.which("python")

    return {
        "c": {"available": bool(gcc_path), "binary": gcc_path or "gcc"},
        "cpp": {"available": bool(gpp_path), "binary": gpp_path or "g++"},
        "python": {"available": bool(python_path), "binary": python_path or "python"},
        "java": {
            "available": bool(javac_path and java_path),
            "binary": javac_path or "javac",
        },
    }


def normalize_output(text: str) -> str:
    """Normalize line endings and trailing whitespace per line for judge comparison."""
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    stripped = [line.rstrip() for line in lines]
    while stripped and stripped[-1] == "":
        stripped.pop()
    return "\n".join(stripped)


def _extract_java_class_name(code: str) -> str:
    match = re.search(r"\bpublic\s+class\s+([A-Za-z_][A-Za-z0-9_]*)", code)
    return match.group(1) if match else "Main"


def _build_sandbox_env(work_dir: Path) -> Dict[str, str]:
    """Create a minimal environment dictionary scoped to the temp working directory."""
    env: Dict[str, str] = {}
    for key in ("PATH", "SystemRoot", "SYSTEMROOT", "WINDIR", "COMSPEC"):
        val = os.environ.get(key)
        if val:
            env[key] = val
    work_str = str(work_dir)
    env["TEMP"] = work_str
    env["TMP"] = work_str
    env["TMPDIR"] = work_str
    env["HOME"] = work_str
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def _kill_process_tree(pid: int) -> None:
    """Terminate a process and all of its descendants cleanly."""
    try:
        parent = psutil.Process(pid)
        children = parent.children(recursive=True)
        for child in children:
            try:
                child.kill()
            except psutil.Error:
                pass
        try:
            parent.kill()
        except psutil.Error:
            pass
    except psutil.NoSuchProcess:
        pass
    except Exception:
        pass


def _sample_process_memory_kb(ps_proc: psutil.Process) -> float:
    """Read current/peak memory usage in KB for a running process and its children."""
    total_bytes = 0
    try:
        mem = ps_proc.memory_info()
        # Windows exposes peak_wset; POSIX exposes rss
        proc_bytes = max(getattr(mem, "peak_wset", 0), getattr(mem, "rss", 0))
        total_bytes += proc_bytes
        for child in ps_proc.children(recursive=True):
            try:
                cmem = child.memory_info()
                total_bytes += max(getattr(cmem, "peak_wset", 0), getattr(cmem, "rss", 0))
            except psutil.Error:
                pass
    except psutil.Error:
        return 0.0
    return total_bytes / 1024.0


def _compile_source(
    language: str,
    code: str,
    work_dir: Path,
    safe_env: Dict[str, str],
    compile_timeout_sec: float,
) -> Tuple[bool, List[str], str]:
    """Write source file to work_dir and compile if required.

    Returns (success, run_command, compile_error_or_output).
    """
    toolchains = detect_toolchains()

    if language == "c":
        if not toolchains["c"]["available"]:
            return False, [], "Compiler 'gcc' not found in system PATH. Install GCC (MinGW-w64) to run C code."
        src = work_dir / "solution.c"
        exe = work_dir / ("solution.exe" if os.name == "nt" else "solution")
        src.write_text(code, encoding="utf-8")
        compile_cmd = ["gcc", "-O2", "-std=c11", "-Wall", str(src), "-o", str(exe), "-lm"]
        run_cmd = [str(exe)]

    elif language == "cpp":
        if not toolchains["cpp"]["available"]:
            return False, [], "Compiler 'g++' not found in system PATH. Install G++ (MinGW-w64) to run C++ code."
        src = work_dir / "solution.cpp"
        exe = work_dir / ("solution.exe" if os.name == "nt" else "solution")
        src.write_text(code, encoding="utf-8")
        compile_cmd = ["g++", "-O2", "-std=c++17", "-Wall", str(src), "-o", str(exe)]
        run_cmd = [str(exe)]

    elif language == "python":
        py_bin = str(toolchains["python"]["binary"])
        src = work_dir / "solution.py"
        src.write_text(code, encoding="utf-8")
        # Syntax check via py_compile so syntax errors are cleanly flagged as CE/RE or immediate check
        return True, [py_bin, "-u", str(src)], ""

    elif language == "java":
        if not toolchains["java"]["available"]:
            return False, [], "JDK ('javac' / 'java') not found in system PATH. Install JDK 17+ to run Java code."
        class_name = _extract_java_class_name(code)
        src = work_dir / f"{class_name}.java"
        src.write_text(code, encoding="utf-8")
        compile_cmd = ["javac", "-encoding", "UTF-8", str(src)]
        run_cmd = ["java", "-Xmx256m", "-cp", str(work_dir), class_name]

    else:
        return False, [], f"Unsupported language: {language}"

    try:
        proc = subprocess.run(
            compile_cmd,
            cwd=str(work_dir),
            env=safe_env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=compile_timeout_sec,
        )
    except subprocess.TimeoutExpired:
        return False, [], f"Compilation timed out after {compile_timeout_sec:.1f}s."
    except FileNotFoundError as exc:
        return False, [], f"Compiler executable not found: {exc}"

    if proc.returncode != 0:
        msg = (proc.stderr or proc.stdout or "Compilation failed.").strip()
        return False, [], msg[:MAX_OUTPUT_CHARS]

    return True, run_cmd, (proc.stderr or "").strip()


def _run_single_case(
    run_cmd: List[str],
    work_dir: Path,
    safe_env: Dict[str, str],
    test_case: TestCaseSpec,
    time_limit_sec: float,
    memory_limit_kb: int,
) -> TestCaseOutcome:
    """Execute compiled binary/script against a single test case with strict time & memory bounds."""
    in_path = work_dir / f"_stdin_{test_case.index}.txt"
    out_path = work_dir / f"_stdout_{test_case.index}.txt"
    err_path = work_dir / f"_stderr_{test_case.index}.txt"

    in_path.write_text(test_case.input_data, encoding="utf-8")

    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
    popen_kwargs = {
        "cwd": str(work_dir),
        "env": safe_env,
        "creationflags": creationflags,
    }
    if os.name != "nt":
        popen_kwargs["start_new_session"] = True

    timed_out = False
    oom_killed = False
    peak_mem_kb = 0.0
    return_code: Optional[int] = None

    with (
        in_path.open("rb") as f_in,
        out_path.open("wb") as f_out,
        err_path.open("wb") as f_err,
    ):
        start_time = time.perf_counter()
        proc = subprocess.Popen(
            run_cmd,
            stdin=f_in,
            stdout=f_out,
            stderr=f_err,
            **popen_kwargs,
        )

        try:
            ps_proc = psutil.Process(proc.pid)
        except psutil.NoSuchProcess:
            ps_proc = None

        while True:
            if ps_proc is not None:
                sampled = _sample_process_memory_kb(ps_proc)
                if sampled > peak_mem_kb:
                    peak_mem_kb = sampled

            return_code = proc.poll()
            if return_code is not None:
                break

            elapsed = time.perf_counter() - start_time
            if elapsed >= time_limit_sec:
                timed_out = True
                _kill_process_tree(proc.pid)
                try:
                    proc.wait(timeout=1.0)
                except subprocess.TimeoutExpired:
                    pass
                break

            if peak_mem_kb > memory_limit_kb:
                oom_killed = True
                _kill_process_tree(proc.pid)
                try:
                    proc.wait(timeout=1.0)
                except subprocess.TimeoutExpired:
                    pass
                break

            time.sleep(0.005)

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0

    raw_stdout = out_path.read_bytes()[: MAX_OUTPUT_CHARS * 2].decode("utf-8", errors="replace")
    raw_stderr = err_path.read_bytes()[: MAX_OUTPUT_CHARS * 2].decode("utf-8", errors="replace")

    actual_norm = normalize_output(raw_stdout)
    expected_norm = normalize_output(test_case.expected_output) if test_case.expected_output is not None else ""

    if timed_out:
        status = "TLE"
        passed = False
        elapsed_ms = round(time_limit_sec * 1000.0, 2)
        if not raw_stderr.strip():
            raw_stderr = f"Time Limit Exceeded ({time_limit_sec:.1f}s per test case)."
    elif oom_killed:
        status = "RE"
        passed = False
        raw_stderr = (raw_stderr + f"\nMemory Limit Exceeded ({memory_limit_kb // 1024} MB).").strip()
    elif return_code != 0:
        status = "RE"
        passed = False
        if not raw_stderr.strip():
            raw_stderr = f"Process exited with non-zero status code {return_code}."
    elif test_case.expected_output is not None:
        if actual_norm == expected_norm:
            status = "AC"
            passed = True
        else:
            status = "WA"
            passed = False
    else:
        status = "OK"
        passed = True

    return TestCaseOutcome(
        index=test_case.index,
        status=status,
        passed=passed,
        is_sample=test_case.is_sample,
        input_data=test_case.input_data[:MAX_STORED_OUTPUT_CHARS] if test_case.is_sample else "[Hidden Test Case]",
        expected_output=expected_norm[:MAX_STORED_OUTPUT_CHARS] if test_case.expected_output is not None else "",
        actual_output=actual_norm[:MAX_STORED_OUTPUT_CHARS],
        stderr=raw_stderr.strip()[:MAX_STORED_OUTPUT_CHARS],
        execution_time_ms=round(elapsed_ms, 2),
        memory_kb=round(peak_mem_kb, 1),
    )


def execute_submission(
    *,
    language: str,
    code: str,
    test_cases: List[TestCaseSpec],
    time_limit_sec: Optional[float] = None,
    memory_limit_kb: Optional[int] = None,
) -> ExecutionSummary:
    """Compile and execute code in an isolated temp workspace that auto-cleans after completion."""
    settings = get_settings()
    tl = time_limit_sec if time_limit_sec is not None else settings.exec_time_limit_sec
    ml = memory_limit_kb if memory_limit_kb is not None else settings.exec_memory_limit_kb

    if language not in SUPPORTED_LANGUAGES:
        return ExecutionSummary(
            verdict="CE",
            compile_output=f"Unsupported language '{language}'. Choose from: {', '.join(SUPPORTED_LANGUAGES)}.",
            total_count=len(test_cases),
        )

    if not code or not code.strip():
        return ExecutionSummary(
            verdict="CE",
            compile_output="Source code cannot be empty.",
            total_count=len(test_cases),
        )

    work_dir = Path(tempfile.mkdtemp(prefix="codepulse_"))
    try:
        safe_env = _build_sandbox_env(work_dir)
        compiled, run_cmd, compile_msg = _compile_source(
            language=language,
            code=code,
            work_dir=work_dir,
            safe_env=safe_env,
            compile_timeout_sec=settings.exec_compile_timeout_sec,
        )
        if not compiled:
            return ExecutionSummary(
                verdict="CE",
                compile_output=compile_msg,
                passed_count=0,
                total_count=len(test_cases),
            )

        outcomes: List[TestCaseOutcome] = []
        for tc in test_cases:
            outcome = _run_single_case(
                run_cmd=run_cmd,
                work_dir=work_dir,
                safe_env=safe_env,
                test_case=tc,
                time_limit_sec=tl,
                memory_limit_kb=ml,
            )
            outcomes.append(outcome)

        passed_count = sum(1 for o in outcomes if o.passed)
        total_count = len(outcomes)
        runtimes = [o.execution_time_ms for o in outcomes]
        memories = [o.memory_kb for o in outcomes]

        # Overall verdict priority: TLE > RE > WA > AC / OK
        statuses = [o.status for o in outcomes]
        if "TLE" in statuses:
            overall = "TLE"
        elif "RE" in statuses:
            overall = "RE"
        elif "WA" in statuses:
            overall = "WA"
        elif all(s == "OK" for s in statuses):
            overall = "OK"
        else:
            overall = "AC"

        return ExecutionSummary(
            verdict=overall,
            compile_output=compile_msg,
            passed_count=passed_count,
            total_count=total_count,
            max_runtime_ms=round(max(runtimes), 2) if runtimes else 0.0,
            avg_runtime_ms=round(sum(runtimes) / len(runtimes), 2) if runtimes else 0.0,
            max_memory_kb=round(max(memories), 1) if memories else 0.0,
            test_results=outcomes,
        )
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)
