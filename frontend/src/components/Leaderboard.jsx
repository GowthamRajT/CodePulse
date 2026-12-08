import React, { useEffect, useState } from "react";
import { Medal, RefreshCw, Trophy } from "lucide-react";
import { api } from "../api/client";

export default function Leaderboard({ currentUsername }) {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadLeaderboard = async () => {
    setLoading(true);
    setError("");
    try {
      const data = await api.getLeaderboard();
      setRows(data);
    } catch (err) {
      setError(err.message || "Failed to load leaderboard.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadLeaderboard();
  }, []);

  return (
    <div className="page-scroll">
      <div className="container-max">
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 12 }}>
          <div>
            <h1 style={{ margin: 0, fontSize: 22, fontWeight: 700, display: "flex", alignItems: "center", gap: 10 }}>
              <Trophy size={22} color="#f59e0b" />
              Global Leaderboard
            </h1>
            <div style={{ fontSize: 13, color: "var(--text-secondary)", marginTop: 3 }}>
              Live SQLite ranking sorted by total problems solved and lowest average AC runtime
            </div>
          </div>

          <button
            type="button"
            className="btn btn-secondary"
            onClick={loadLeaderboard}
            disabled={loading}
          >
            <RefreshCw size={14} /> Refresh
          </button>
        </div>

        {error && (
          <div className="card" style={{ borderColor: "rgba(239,68,68,0.4)", color: "var(--hard)" }}>
            {error}
          </div>
        )}

        <div className="card">
          <div style={{ overflowX: "auto" }}>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Rank</th>
                  <th>Coder</th>
                  <th>Solved</th>
                  <th>Breakdown (E / M / H)</th>
                  <th>Avg Runtime</th>
                  <th>Avg Memory</th>
                  <th>Acceptance</th>
                  <th>Submissions</th>
                </tr>
              </thead>
              <tbody>
                {rows.map((row) => {
                  const isCurrent = row.username === currentUsername;
                  const medalColor =
                    row.rank === 1
                      ? "#fbbf24"
                      : row.rank === 2
                      ? "#cbd5e1"
                      : row.rank === 3
                      ? "#d97706"
                      : null;

                  return (
                    <tr
                      key={row.username}
                      style={
                        isCurrent
                          ? { background: "rgba(16, 185, 129, 0.08)" }
                          : undefined
                      }
                    >
                      <td className="mono" style={{ fontWeight: 700 }}>
                        <span style={{ display: "inline-flex", alignItems: "center", gap: 6 }}>
                          {medalColor && <Medal size={15} color={medalColor} />}
                          #{row.rank}
                        </span>
                      </td>
                      <td>
                        <div style={{ fontWeight: 600 }}>
                          {row.display_name}
                          {isCurrent && (
                            <span
                              style={{
                                marginLeft: 8,
                                fontSize: 10.5,
                                padding: "2px 6px",
                                borderRadius: 999,
                                background: "var(--easy-bg)",
                                color: "var(--easy)",
                              }}
                            >
                              YOU
                            </span>
                          )}
                        </div>
                        <div className="mono" style={{ fontSize: 11.5, color: "var(--text-muted)" }}>
                          @{row.username}
                        </div>
                      </td>
                      <td className="mono" style={{ fontSize: 15, fontWeight: 700, color: "var(--easy)" }}>
                        {row.problems_solved}
                      </td>
                      <td>
                        <div style={{ display: "flex", gap: 6 }}>
                          <span className="diff-badge diff-Easy">{row.easy_solved}E</span>
                          <span className="diff-badge diff-Medium">{row.medium_solved}M</span>
                          <span className="diff-badge diff-Hard">{row.hard_solved}H</span>
                        </div>
                      </td>
                      <td className="mono">
                        {row.problems_solved > 0 ? `${row.avg_runtime_ms} ms` : "—"}
                      </td>
                      <td className="mono">
                        {row.problems_solved > 0 ? `${row.avg_memory_kb} KB` : "—"}
                      </td>
                      <td className="mono">{row.acceptance_rate}%</td>
                      <td className="mono">
                        {row.ac_submissions}/{row.total_submissions}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
