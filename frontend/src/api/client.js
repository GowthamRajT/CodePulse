const API_BASE = import.meta.env.VITE_API_BASE_URL || "";

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const payload = await res.json();
      if (payload?.detail) detail = payload.detail;
    } catch {
      // ignore parse errors
    }
    throw new Error(detail);
  }

  return res.json();
}

export const api = {
  getHealth: () => request("/api/health"),

  listProblems: (username) =>
    request(`/api/problems?username=${encodeURIComponent(username)}`),

  getProblem: (slug, username) =>
    request(`/api/problems/${encodeURIComponent(slug)}?username=${encodeURIComponent(username)}`),

  executeCode: ({ problemSlug, language, code, customInput = null }) =>
    request("/api/execute", {
      method: "POST",
      body: JSON.stringify({
        problem_slug: problemSlug,
        language,
        code,
        custom_input: customInput,
      }),
    }),

  submitCode: ({ username, problemSlug, language, code }) =>
    request("/api/submit", {
      method: "POST",
      body: JSON.stringify({
        username,
        problem_slug: problemSlug,
        language,
        code,
      }),
    }),

  getAnalytics: (username) =>
    request(`/api/analytics/${encodeURIComponent(username)}`),

  getLeaderboard: () => request("/api/leaderboard"),

  listUsers: () => request("/api/users"),

  switchUser: (username, displayName) =>
    request("/api/users", {
      method: "POST",
      body: JSON.stringify({ username, display_name: displayName }),
    }),

  getSubmissionDetail: (uid) =>
    request(`/api/submissions/${encodeURIComponent(uid)}`),
};
