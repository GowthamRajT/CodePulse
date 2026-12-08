"""Code execution (/api/execute) and full judging (/api/submit) endpoints."""

import asyncio
from datetime import datetime, timezone
from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.mongo_db import document_store
from app.db.sqlite_db import get_db, normalize_username, record_submission_stat
from app.engine.executor import TestCaseSpec, execute_submission
from app.schemas.models import (
    ExecuteRequest,
    JudgeResponseOut,
    SubmitRequest,
    TestCaseResultOut,
)

router = APIRouter(prefix="/api", tags=["judge"])


def _to_result_models(summary) -> List[TestCaseResultOut]:
    return [
        TestCaseResultOut(
            index=r.index,
            status=r.status,
            passed=r.passed,
            is_sample=r.is_sample,
            input_data=r.input_data,
            expected_output=r.expected_output,
            actual_output=r.actual_output,
            stderr=r.stderr,
            execution_time_ms=r.execution_time_ms,
            memory_kb=r.memory_kb,
        )
        for r in summary.test_results
    ]


@router.post("/execute", response_model=JudgeResponseOut)
async def execute_code(payload: ExecuteRequest):
    """Run code against sample test cases or custom stdin without recording a leaderboard submission."""
    problem = await document_store.get_problem(payload.problem_slug)
    if not problem:
        raise HTTPException(status_code=404, detail=f"Problem '{payload.problem_slug}' not found.")

    if payload.custom_input is not None:
        mode = "custom"
        specs = [
            TestCaseSpec(
                index=1,
                input_data=payload.custom_input,
                expected_output=None,
                is_sample=True,
            )
        ]
    else:
        mode = "samples"
        specs = [
            TestCaseSpec(
                index=idx,
                input_data=tc["input"],
                expected_output=tc["output"],
                is_sample=True,
            )
            for idx, tc in enumerate(problem.get("sample_test_cases", []), start=1)
        ]

    summary = await asyncio.to_thread(
        execute_submission,
        language=payload.language,
        code=payload.code,
        test_cases=specs,
    )

    return JudgeResponseOut(
        submission_uid=None,
        mode=mode,
        problem_slug=payload.problem_slug,
        language=payload.language,
        verdict=summary.verdict,
        compile_output=summary.compile_output,
        passed_count=summary.passed_count,
        total_count=summary.total_count,
        max_runtime_ms=summary.max_runtime_ms,
        avg_runtime_ms=summary.avg_runtime_ms,
        max_memory_kb=summary.max_memory_kb,
        test_results=_to_result_models(summary),
    )


@router.post("/submit", response_model=JudgeResponseOut)
async def submit_code(
    payload: SubmitRequest,
    db: Session = Depends(get_db),
):
    """Judge code against all sample + hidden test cases and persist telemetry + full submission log."""
    problem = await document_store.get_problem(payload.problem_slug)
    if not problem:
        raise HTTPException(status_code=404, detail=f"Problem '{payload.problem_slug}' not found.")

    specs: List[TestCaseSpec] = []
    idx = 1
    for tc in problem.get("sample_test_cases", []):
        specs.append(
            TestCaseSpec(
                index=idx,
                input_data=tc["input"],
                expected_output=tc["output"],
                is_sample=True,
            )
        )
        idx += 1

    for tc in problem.get("hidden_test_cases", []):
        specs.append(
            TestCaseSpec(
                index=idx,
                input_data=tc["input"],
                expected_output=tc["output"],
                is_sample=False,
            )
        )
        idx += 1

    summary = await asyncio.to_thread(
        execute_submission,
        language=payload.language,
        code=payload.code,
        test_cases=specs,
    )

    submission_uid = str(uuid.uuid4())
    norm_user = normalize_username(payload.username)
    created_at = datetime.now(timezone.utc)

    # Persist relational performance metrics to SQLite
    record_submission_stat(
        db,
        submission_uid=submission_uid,
        username=norm_user,
        problem_slug=problem["slug"],
        problem_title=problem["title"],
        difficulty=problem["difficulty"],
        language=payload.language,
        verdict=summary.verdict,
        runtime_ms=summary.max_runtime_ms,
        memory_kb=summary.max_memory_kb,
        passed_count=summary.passed_count,
        total_count=summary.total_count,
        created_at=created_at,
    )

    result_models = _to_result_models(summary)

    # Persist full code + per-test-case log to MongoDB (or JSON fallback)
    await document_store.insert_submission_log(
        {
            "submission_uid": submission_uid,
            "username": norm_user,
            "problem_slug": problem["slug"],
            "problem_title": problem["title"],
            "difficulty": problem["difficulty"],
            "language": payload.language,
            "code": payload.code,
            "verdict": summary.verdict,
            "compile_output": summary.compile_output,
            "passed_count": summary.passed_count,
            "total_count": summary.total_count,
            "max_runtime_ms": summary.max_runtime_ms,
            "avg_runtime_ms": summary.avg_runtime_ms,
            "max_memory_kb": summary.max_memory_kb,
            "test_results": [r.model_dump() for r in result_models],
            "created_at": created_at.isoformat(),
        }
    )

    return JudgeResponseOut(
        submission_uid=submission_uid,
        mode="submit",
        problem_slug=problem["slug"],
        language=payload.language,
        verdict=summary.verdict,
        compile_output=summary.compile_output,
        passed_count=summary.passed_count,
        total_count=summary.total_count,
        max_runtime_ms=summary.max_runtime_ms,
        avg_runtime_ms=summary.avg_runtime_ms,
        max_memory_kb=summary.max_memory_kb,
        test_results=result_models,
    )


@router.get("/submissions")
async def list_submissions(
    username: Optional[str] = Query(default=None),
    problem_slug: Optional[str] = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
):
    """Fetch recent submission logs from MongoDB / JSON fallback."""
    norm_user = normalize_username(username) if username and username.lower() != "all" else None
    logs = await document_store.get_submission_logs(
        username=norm_user,
        problem_slug=problem_slug,
        limit=limit,
    )
    return logs


@router.get("/submissions/{submission_uid}")
async def get_submission_detail(submission_uid: str):
    """Fetch a single full submission log including source code."""
    doc = await document_store.get_submission_log_by_uid(submission_uid)
    if not doc:
        raise HTTPException(status_code=404, detail="Submission log not found.")
    return doc
