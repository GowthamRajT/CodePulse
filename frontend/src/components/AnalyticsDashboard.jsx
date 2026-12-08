import React, { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Code2, RefreshCw, X } from "lucide-react";
import { api } from "../api/client";

const VERDICT_COLORS = {
  AC: "#10b981",
  WA: "#ef4444",
  TLE: "#f59e0b",
  RE: "#fb7185",
  CE: "#a855f7",
};

const DIFF_COLORS = {
  Easy: "#10b981",
  Medium: "#f59e0b",
  Hard: "#ef4444",
};

export default function AnalyticsDashboard({ username, onOpenProblem }) {
  const [scope, setScope] = useState("all");
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [inspectLog, setInspectLog] = useState(null);
  const [inspectError, setInspectError] = useState("");

  const fetchAnalytics = async (targetScope) => {
    setLoading(true);
    setError("");
    try {
      const res = await api.getAnalytics(targetScope === "user" ? username : "all");
      setData(res);
    } catch (err) {
      setError(err.message || "Failed to load analytics.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAnalytics(scope);
  }, [scope, username]);

  const handleInspectSubmission = async (uid) => {
    setInspectError("");
    try {
      const doc = await api.getSubmissionDetail(uid);
      setInspectLog(doc);
    } catch (err) {
      setInspectError(err.message || "Detailed source log is only stored for live submissions.");
    }
  };

  const pieData = (data?.verdict_distribution || []).filter((d) => d.count > 0);
  const langData = data?.language_comparison || [];

  return (
    <div className="page-scroll">
      <div className="container-max">
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 12 }}>
          <div>
            <h1 style={{ margin: 0, fontSize: 22, fontWeight: 700 }}>Performance Analytics</h1>
            <div style={{ fontSize: 13, color: "var(--text-secondary)", marginTop: 3 }}>
              Real-time SQLite verdict telemetry, difficulty progress, and multi-language runtime benchmarks
            </div>
          </div>

          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <div className="nav-tabs">
              <button
                type="button"
                className={`nav-tab ${scope === "user" ? "active" : ""}`}
                onClick={() => setScope("user")}
              >
                @{username}
              </button>
              <button
                type="button"
                className={`nav-tab ${scope === "all" ? "active" : ""}`}
                onClick={() => setScope("all")}
              >
                Platform Global
              </button>
            </div>

            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => fetchAnalytics(scope)}
              disabled={loading}
            >
              <RefreshCw size={14} /> Refresh
            </button>
          </div>
        </div>

        {error && (
          <div className="card" style={{ borderColor: "rgba(239,68,68,0.4)", color: "var(--hard)" }}>
            {error}
          </div>
        )}

        {inspectError && (
          <div className="card" style={{ borderColor: "rgba(245,158,11,0.4)", color: "var(--medium)" }}>
            {inspectError}
          </div>
        )}

        {data && (
          <>
            {/* Top Summary Cards */}
            <div className="stats-grid-4">
              <div className="card">
                <div className="stat-label">Problems Solved</div>
                <div className="stat-value" style={{ color: "var(--easy)" }}>
                  {data.total_solved} / {data.total_problems}
                </div>
                <div className="stat-label">Unique accepted problems</div>
              </div>

              <div className="card">
                <div className="stat-label">Total Submissions</div>
                <div className="stat-value">{data.total_submissions}</div>
                <div className="stat-label">Scope: {data.scope === "global" ? "All Users" : `@${data.scope}`}</div>
              </div>

              <div className="card">
                <div className="stat-label">Acceptance Rate</div>
                <div className="stat-value" style={{ color: "var(--accent-cyan)" }}>
                  {data.acceptance_rate}%
                </div>
                <div className="stat-label">AC / Total submissions</div>
              </div>

              <div className="card">
                <div className="stat-label" style={{ marginBottom: 8 }}>Solved by Difficulty</div>
                <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                  {data.solved_by_difficulty.map((row) => {
                    const pct = row.total > 0 ? Math.round((row.solved / row.total) * 100) : 0;
                    return (
                      <div key={row.difficulty}>
                        <div style={{ display: "flex", justifyContent: "space-between", fontSize: 12, marginBottom: 3 }}>
                          <span style={{ color: DIFF_COLORS[row.difficulty], fontWeight: 600 }}>
                            {row.difficulty}
                          </span>
                          <span className="mono">
                            {row.solved}/{row.total}
                          </span>
                        </div>
                        <div className="progress-track">
                          <div
                            className="progress-fill"
                            style={{ width: `${pct}%`, background: DIFF_COLORS[row.difficulty] }}
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            </div>

            {/* Charts Grid */}
            <div className="charts-grid-2">
              <div className="card">
                <h2 className="card-title">Verdict Distribution (AC / WA / TLE / RE)</h2>
                {pieData.length === 0 ? (
                  <div style={{ height: 260, display: "grid", placeItems: "center", color: "var(--text-muted)", fontSize: 13 }}>
                    No submissions yet in this scope.
                  </div>
                ) : (
                  <div style={{ width: "100%", height: 270 }}>
                    <ResponsiveContainer>
                      <PieChart>
                        <Pie
                          data={pieData}
                          dataKey="count"
                          nameKey="verdict"
                          cx="50%"
                          cy="50%"
                          innerRadius={58}
                          outerRadius={94}
                          paddingAngle={3}
                        >
                          {pieData.map((entry) => (
                            <Cell
                              key={entry.verdict}
                              fill={VERDICT_COLORS[entry.verdict] || "#64748b"}
                            />
                          ))}
                        </Pie>
                        <Tooltip
                          contentStyle={{
                            background: "#171e2e",
                            border: "1px solid #32405f",
                            borderRadius: 8,
                            color: "#eef2ff",
                          }}
                        />
                        <Legend />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                )}
              </div>

              <div className="card">
                <h2 className="card-title">Average Runtime Across Languages (ms)</h2>
                {langData.every((l) => l.total_runs === 0) ? (
                  <div style={{ height: 260, display: "grid", placeItems: "center", color: "var(--text-muted)", fontSize: 13 }}>
                    Submit solutions across languages to compare execution times.
                  </div>
                ) : (
                  <div style={{ width: "100%", height: 270 }}>
                    <ResponsiveContainer>
                      <BarChart data={langData} margin={{ top: 10, right: 16, left: 0, bottom: 5 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#222c42" />
                        <XAxis dataKey="label" stroke="#9aa7c7" />
                        <YAxis stroke="#9aa7c7" unit=" ms" />
                        <Tooltip
                          contentStyle={{
                            background: "#171e2e",
                            border: "1px solid #32405f",
                            borderRadius: 8,
                            color: "#eef2ff",
                          }}
                          formatter={(value, _name, item) => [
                            `${value} ms (Peak avg mem: ${item.payload.avg_memory_kb} KB, Runs: ${item.payload.total_runs})`,
                            "Avg Runtime",
                          ]}
                        />
                        <Bar dataKey="avg_runtime_ms" name="Avg Runtime (ms)" fill="#38bdf8" radius={[6, 6, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                )}
              </div>
            </div>

            {/* Recent Submissions */}
            <div className="card">
              <h2 className="card-title">
                <span>Recent Submissions</span>
                <span style={{ fontSize: 12, fontWeight: 400, color: "var(--text-muted)" }}>
                  Click a live submission to inspect code & test case metrics
                </span>
              </h2>
              {data.recent_submissions.length === 0 ? (
                <div style={{ color: "var(--text-muted)", fontSize: 13 }}>No submissions recorded yet.</div>
              ) : (
                <div style={{ overflowX: "auto" }}>
                  <table className="data-table">
                    <thead>
                      <tr>
                        <th>User</th>
                        <th>Problem</th>
                        <th>Difficulty</th>
                        <th>Language</th>
                        <th>Verdict</th>
                        <th>Runtime</th>
                        <th>Memory</th>
                        <th>Tests</th>
                        <th>Code</th>
                      </tr>
                    </thead>
                    <tbody>
                      {data.recent_submissions.map((sub) => (
                        <tr key={sub.submission_uid}>
                          <td className="mono">@{sub.username}</td>
                          <td>
                            <button
                              type="button"
                              onClick={() => onOpenProblem(sub.problem_slug)}
                              style={{
                                background: "none",
                                border: "none",
                                color: "var(--accent-cyan)",
                                cursor: "pointer",
                                padding: 0,
                                fontWeight: 500,
                                fontSize: 13,
                              }}
                            >
                              {sub.problem_title}
                            </button>
                          </td>
                          <td>
                            <span className={`diff-badge diff-${sub.difficulty}`}>{sub.difficulty}</span>
                          </td>
                          <td className="mono">{sub.language.toUpperCase()}</td>
                          <td>
                            <span className={`verdict-badge verdict-${sub.verdict}`} style={{ padding: "2px 8px", fontSize: 11.5 }}>
                              {sub.verdict}
                            </span>
                          </td>
                          <td className="mono">{sub.runtime_ms} ms</td>
                          <td className="mono">{sub.memory_kb} KB</td>
                          <td className="mono">
                            {sub.passed_count}/{sub.total_count}
                          </td>
                          <td>
                            <button
                              type="button"
                              className="btn btn-ghost"
                              style={{ padding: "3px 8px", fontSize: 11.5 }}
                              onClick={() => handleInspectSubmission(sub.submission_uid)}
                            >
                              <Code2 size={12} /> View
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </>
        )}

        {inspectLog && (
          <div
            style={{
              position: "fixed",
              inset: 0,
              background: "rgba(0,0,0,0.7)",
              display: "grid",
              placeItems: "center",
              zIndex: 100,
              padding: 20,
            }}
          >
            <div
              className="card"
              style={{
                width: "min(820px, 100%)",
                maxHeight: "85vh",
                overflowY: "auto",
                background: "var(--bg-elevated)",
              }}
            >
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
                <div>
                  <strong>{inspectLog.problem_title}</strong>{" "}
                  <span className={`verdict-badge verdict-${inspectLog.verdict}`} style={{ marginLeft: 8, padding: "2px 8px", fontSize: 11.5 }}>
                    {inspectLog.verdict}
                  </span>
                </div>
                <button type="button" className="btn btn-ghost" onClick={() => setInspectLog(null)}>
                  <X size={15} />
                </button>
              </div>
              <div style={{ fontSize: 12, color: "var(--text-secondary)", marginBottom: 10 }}>
                @{inspectLog.username} • {inspectLog.language.toUpperCase()} • Max {inspectLog.max_runtime_ms} ms • Peak {inspectLog.max_memory_kb} KB
              </div>
              <pre className="code-block" style={{ maxHeight: 360, overflowY: "auto" }}>
                {inspectLog.code}
              </pre>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
