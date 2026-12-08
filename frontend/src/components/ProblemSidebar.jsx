import React from "react";
import { CheckCircle2, ChevronLeft, ChevronRight, Circle } from "lucide-react";

export default function ProblemSidebar({
  problems,
  selectedSlug,
  onSelect,
  collapsed,
  onToggleCollapse,
}) {
  if (collapsed) {
    return (
      <aside className="problem-sidebar" style={{ alignItems: "center", paddingTop: 10 }}>
        <button
          type="button"
          className="btn btn-ghost"
          style={{ padding: 6 }}
          onClick={onToggleCollapse}
          title="Expand problem list"
        >
          <ChevronRight size={16} />
        </button>
      </aside>
    );
  }

  const solvedCount = problems.filter((p) => p.solved).length;

  return (
    <aside className="problem-sidebar">
      <div className="sidebar-header">
        <span>
          Problems ({solvedCount}/{problems.length})
        </span>
        <button
          type="button"
          className="btn btn-ghost"
          style={{ padding: 4 }}
          onClick={onToggleCollapse}
          title="Collapse problem list"
        >
          <ChevronLeft size={15} />
        </button>
      </div>

      <div className="problem-list">
        {problems.map((prob) => (
          <button
            key={prob.slug}
            type="button"
            className={`problem-item ${prob.slug === selectedSlug ? "active" : ""}`}
            onClick={() => onSelect(prob.slug)}
          >
            <div className="problem-item-top">
              <span className="problem-item-title">
                {prob.order}. {prob.title}
              </span>
              {prob.solved ? (
                <CheckCircle2 size={15} color="var(--easy)" style={{ flexShrink: 0 }} />
              ) : (
                <Circle size={14} color="var(--text-muted)" style={{ flexShrink: 0 }} />
              )}
            </div>
            <div className="problem-item-meta">
              <span className={`diff-badge diff-${prob.difficulty}`}>{prob.difficulty}</span>
              <span>{prob.sample_count + prob.hidden_count} tests</span>
            </div>
          </button>
        ))}
      </div>
    </aside>
  );
}
