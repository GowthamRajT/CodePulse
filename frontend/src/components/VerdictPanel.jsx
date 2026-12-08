import React, { useEffect, useState } from "react";
import { AlertTriangle, CheckCircle2, Clock, Cpu, XCircle } from "lucide-react";

const VERDICT_LABELS = {
  AC: "Accepted",
  WA: "Wrong Answer",
  TLE: "Time Limit Exceeded",
  RE: "Runtime Error",
  CE: "Compilation Error",
  OK: "Executed (Custom Input)",
};

function dotColor(status) {
  if (status === "AC" || status === "OK") return "var(--verdict-ac)";
  if (status === "TLE") return "var(--verdict-tle)";
  if (status === "RE") return "var(--verdict-re)";
  return "var(--verdict-wa)";
}

export default function VerdictPanel({ result, running, error }) {
  const [selectedIdx, setSelectedIdx] = useState(0);

  useEffect(() => {
    if (result?.test_results?.length) {
      const firstFail = result.test_results.findIndex((t) => !t.passed);
      setSelectedIdx(firstFail >= 0 ? firstFail : 0);
    } else {
      setSelectedIdx(0);
    }
  }, [result]);

  if (running) {
    return (
      <div style={{ color: "var(--text-secondary)", fontSize: 13, padding: "12px 0" }}>
        Compiling and running in isolated sandbox...
      </div>
    );
  }

  if (error) {
    return (
      <div className="sample-card" style={{ borderColor: "rgba(239,68,68,0.4)" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 8, color: "var(--verdict-wa)", fontWeight: 600 }}>
          <AlertTriangle size={15} /> Judge Request Error
        </div>
        <pre className="code-block" style={{ marginTop: 8 }}>{error}</pre>
      </div>
    );
  }

  if (!result) {
    return (
      <div style={{ color: "var(--text-muted)", fontSize: 13, padding: "10px 0" }}>
        Click <strong>Run Sample Tests</strong> to test against visible examples, or{" "}
        <strong>Submit Solution</strong> to run all 7 test cases and update your analytics.
      </div>
    );
  }

  const selectedCase = result.test_results?.[selectedIdx];

  return (
    <div>
      <div className="verdict-banner">
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <span className={`verdict-badge verdict-${result.verdict}`}>
            {result.verdict === "AC" || result.verdict === "OK" ? (
              <CheckCircle2 size={14} />
            ) : (
              <XCircle size={14} />
            )}
            {result.verdict} — {VERDICT_LABELS[result.verdict] || result.verdict}
          </span>
          {result.mode !== "custom" && result.verdict !== "CE" && (
            <span style={{ fontSize: 12.5, color: "var(--text-secondary)" }}>
              {result.passed_count}/{result.total_count} test cases passed
            </span>
          )}
        </div>

        <div className="metric-strip">
          <span style={{ display: "inline-flex", alignItems: "center", gap: 4 }}>
            <Clock size={12} /> Max {result.max_runtime_ms} ms
          </span>
          <span style={{ display: "inline-flex", alignItems: "center", gap: 4 }}>
            <Cpu size={12} /> Peak {result.max_memory_kb} KB
          </span>
        </div>
      </div>

      {result.verdict === "CE" && (
        <div>
          <div style={{ fontSize: 12, color: "var(--text-secondary)", marginBottom: 4 }}>
            Compiler Output
          </div>
          <pre className="code-block" style={{ color: "#e9d5ff" }}>
            {result.compile_output || "Compilation failed."}
          </pre>
        </div>
      )}

      {result.test_results && result.test_results.length > 0 && (
        <>
          <div className="tc-pills">
            {result.test_results.map((tc, idx) => (
              <button
                key={tc.index}
                type="button"
                className={`tc-pill ${idx === selectedIdx ? "selected" : ""}`}
                onClick={() => setSelectedIdx(idx)}
              >
                <span className="tc-pill-dot" style={{ background: dotColor(tc.status) }} />
                {tc.is_sample ? `Sample ${tc.index}` : `Hidden ${tc.index}`}
                <span style={{ opacity: 0.75 }}>({tc.status})</span>
              </button>
            ))}
          </div>

          {selectedCase && (
            <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
              <div className="metric-strip" style={{ fontSize: 11.5 }}>
                <span>
                  Status: <strong style={{ color: dotColor(selectedCase.status) }}>{selectedCase.status}</strong>
                </span>
                <span>Runtime: {selectedCase.execution_time_ms} ms</span>
                <span>Memory: {selectedCase.memory_kb} KB</span>
              </div>

              {selectedCase.is_sample && (
                <div>
                  <div style={{ fontSize: 11, color: "var(--text-muted)" }}>Input</div>
                  <pre className="code-block">{selectedCase.input_data || "(empty)"}</pre>
                </div>
              )}

              <div className={result.mode === "custom" ? "" : "sample-grid"}>
                <div>
                  <div style={{ fontSize: 11, color: "var(--text-muted)" }}>Actual Output</div>
                  <pre className="code-block">{selectedCase.actual_output || "(empty)"}</pre>
                </div>
                {result.mode !== "custom" && (
                  <div>
                    <div style={{ fontSize: 11, color: "var(--text-muted)" }}>Expected Output</div>
                    <pre className="code-block">{selectedCase.expected_output || "(empty)"}</pre>
                  </div>
                )}
              </div>

              {selectedCase.stderr && (
                <div>
                  <div style={{ fontSize: 11, color: "var(--verdict-re)" }}>Stderr / Diagnostic</div>
                  <pre className="code-block" style={{ color: "#fecdd3" }}>
                    {selectedCase.stderr}
                  </pre>
                </div>
              )}
            </div>
          )}
        </>
      )}
    </div>
  );
}
