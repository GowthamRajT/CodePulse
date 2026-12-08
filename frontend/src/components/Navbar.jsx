import React, { useState } from "react";
import { Activity, BarChart3, Code2, Trophy, User, Check } from "lucide-react";

export default function Navbar({
  activeView,
  setActiveView,
  username,
  onSwitchUser,
  health,
}) {
  const [popoverOpen, setPopoverOpen] = useState(false);
  const [handleInput, setHandleInput] = useState(username);

  const handleSubmit = (e) => {
    e.preventDefault();
    const trimmed = handleInput.trim();
    if (!trimmed) return;
    onSwitchUser(trimmed);
    setPopoverOpen(false);
  };

  const missingCompilers = health?.toolchains
    ? Object.entries(health.toolchains)
        .filter(([, info]) => !info.available)
        .map(([lang]) => lang.toUpperCase())
    : [];

  return (
    <header className="navbar" style={{ position: "relative" }}>
      <div className="brand">
        <div className="brand-icon">
          <Activity size={18} strokeWidth={2.4} />
        </div>
        <span>CodePulse</span>
        <span className="brand-sub">Multi-Language Judge</span>
      </div>

      <nav className="nav-tabs" aria-label="Primary navigation">
        <button
          type="button"
          className={`nav-tab ${activeView === "workspace" ? "active" : ""}`}
          onClick={() => setActiveView("workspace")}
        >
          <Code2 size={15} />
          Workspace
        </button>
        <button
          type="button"
          className={`nav-tab ${activeView === "analytics" ? "active" : ""}`}
          onClick={() => setActiveView("analytics")}
        >
          <BarChart3 size={15} />
          Analytics
        </button>
        <button
          type="button"
          className={`nav-tab ${activeView === "leaderboard" ? "active" : ""}`}
          onClick={() => setActiveView("leaderboard")}
        >
          <Trophy size={15} />
          Leaderboard
        </button>
      </nav>

      <div className="nav-right">
        {health && (
          <div
            className="status-pill"
            title={
              missingCompilers.length > 0
                ? `Missing local compilers: ${missingCompilers.join(", ")}. Store: ${health.document_store}`
                : `All toolchains ready. Store: ${health.document_store}`
            }
          >
            <span className={`status-dot ${missingCompilers.length > 0 ? "warn" : ""}`} />
            <span>
              {health.document_store === "mongodb" ? "MongoDB" : "JSON Fallback"} + SQLite
            </span>
          </div>
        )}

        <button
          type="button"
          className="user-pill"
          onClick={() => {
            setHandleInput(username);
            setPopoverOpen((prev) => !prev);
          }}
        >
          <User size={14} />
          <span>@{username}</span>
        </button>
      </div>

      {popoverOpen && (
        <div className="user-popover">
          <div style={{ fontSize: 12, fontWeight: 600, marginBottom: 8, color: "var(--text-secondary)" }}>
            Switch or Create Coder Handle
          </div>
          <form onSubmit={handleSubmit} style={{ display: "flex", gap: 6 }}>
            <input
              type="text"
              value={handleInput}
              onChange={(e) => setHandleInput(e.target.value)}
              placeholder="e.g. alex_dev"
              maxLength={40}
              style={{
                flex: 1,
                background: "var(--bg-code)",
                border: "1px solid var(--border-strong)",
                borderRadius: 6,
                padding: "6px 9px",
                color: "var(--text-primary)",
                fontSize: 13,
                outline: "none",
              }}
            />
            <button type="submit" className="btn btn-primary" style={{ padding: "6px 10px" }}>
              <Check size={14} />
            </button>
          </form>
          <div style={{ marginTop: 10, display: "flex", flexWrap: "wrap", gap: 6 }}>
            {["developer", "ada_lovelace", "linus_torvalds"].map((preset) => (
              <button
                key={preset}
                type="button"
                className="btn btn-ghost"
                style={{ fontSize: 11, padding: "3px 8px" }}
                onClick={() => {
                  onSwitchUser(preset);
                  setPopoverOpen(false);
                }}
              >
                @{preset}
              </button>
            ))}
          </div>
        </div>
      )}
    </header>
  );
}
