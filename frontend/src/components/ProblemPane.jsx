import React from "react";
import { CheckCircle2, Clock, Copy, Cpu, Terminal } from "lucide-react";

function renderFormattedText(text) {
  // Lightweight inline markdown renderer for **bold** and `code` spans
  const parts = text.split(/(`[^`]+`|\*\*[^*]+\*\*)/g);
  return parts.map((part, idx) => {
    if (part.startsWith("`") && part.endsWith("`")) {
      return (
        <code key={idx} className="inline-code">
          {part.slice(1, -1)}
        </code>
      );
    }
    if (part.startsWith("**") && part.endsWith("**")) {
      return <strong key={idx}>{part.slice(2, -2)}</strong>;
    }
    return <React.Fragment key={idx}>{part}</React.Fragment>;
  });
}

export default function ProblemPane({ problem, loading, onUseAsCustomInput }) {
  if (loading || !problem) {
    return (
      <section className="problem-pane">
        <div style={{ color: "var(--text-muted)", fontSize: 14 }}>
          {loading ? "Loading problem specification..." : "Select a problem to begin."}
        </div>
      </section>
    );
  }

  return (
    <section className="problem-pane">
      <div className="problem-header">
        <div className="problem-title-row">
          <h1 className="problem-title">
            {problem.order}. {problem.title}
          </h1>
          {problem.solved && (
            <span
              style={{
                display: "inline-flex",
                alignItems: "center",
                gap: 5,
                fontSize: 12,
                fontWeight: 600,
                color: "var(--easy)",
              }}
            >
              <CheckCircle2 size={15} /> Solved
            </span>
          )}
        </div>

        <div className="problem-meta-row">
          <span className={`diff-badge diff-${problem.difficulty}`}>{problem.difficulty}</span>
          {problem.tags.map((tag) => (
            <span key={tag} className="tag-chip">
              {tag}
            </span>
          ))}
          <span className="limit-chip">
            <Clock size={12} /> {problem.time_limit_ms} ms
          </span>
          <span className="limit-chip">
            <Cpu size={12} /> {problem.memory_limit_mb} MB
          </span>
        </div>
      </div>

      <div className="prose-text">{renderFormattedText(problem.description)}</div>

      <h3 className="section-heading">Input Format</h3>
      <div className="prose-text">{renderFormattedText(problem.input_format)}</div>

      <h3 className="section-heading">Output Format</h3>
      <div className="prose-text">{renderFormattedText(problem.output_format)}</div>

      <h3 className="section-heading">Sample Test Cases</h3>
      {problem.sample_test_cases.map((tc, idx) => (
        <div key={idx} className="sample-card">
          <div className="sample-card-header">
            <span>Sample #{idx + 1}</span>
            <div style={{ display: "flex", gap: 6 }}>
              <button
                type="button"
                className="btn btn-ghost"
                style={{ fontSize: 11, padding: "2px 8px" }}
                onClick={() => navigator.clipboard?.writeText(tc.input)}
                title="Copy sample input"
              >
                <Copy size={11} /> Copy
              </button>
              <button
                type="button"
                className="btn btn-ghost"
                style={{ fontSize: 11, padding: "2px 8px" }}
                onClick={() => onUseAsCustomInput(tc.input)}
                title="Load into Custom Input console"
              >
                <Terminal size={11} /> Use Input
              </button>
            </div>
          </div>

          <div className="sample-grid">
            <div>
              <div style={{ fontSize: 11, color: "var(--text-muted)" }}>Input</div>
              <pre className="code-block">{tc.input}</pre>
            </div>
            <div>
              <div style={{ fontSize: 11, color: "var(--text-muted)" }}>Expected Output</div>
              <pre className="code-block">{tc.output}</pre>
            </div>
          </div>

          {tc.explanation && (
            <div style={{ marginTop: 8, fontSize: 12.5, color: "var(--text-secondary)" }}>
              {tc.explanation}
            </div>
          )}
        </div>
      ))}

      <h3 className="section-heading">Constraints</h3>
      <ul className="constraints-list">
        {problem.constraints.map((c, idx) => (
          <li key={idx}>{c}</li>
        ))}
      </ul>

      <div style={{ marginTop: 18, fontSize: 12, color: "var(--text-muted)" }}>
        Includes {problem.sample_test_cases.length} visible sample tests and{" "}
        {problem.hidden_test_count} hidden edge-case tests on submission.
      </div>
    </section>
  );
}
