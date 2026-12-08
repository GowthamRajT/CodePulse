"""Integration tests for CodePulse FastAPI endpoints and sandboxed execution engine."""

import shutil
from fastapi.testclient import TestClient
import pytest

from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as tc:
        yield tc


def test_health_and_seeded_problems(client: TestClient):
    health = client.get("/api/health")
    assert health.status_code == 200
    hdata = health.json()
    assert hdata["status"] == "ok"
    assert hdata["sqlite"] == "connected"
    assert hdata["document_store"] in ("mongodb", "json_fallback")

    probs = client.get("/api/problems")
    assert probs.status_code == 200
    plist = probs.json()
    assert len(plist) == 6
    for p in plist:
        assert p["sample_count"] == 2
        assert p["hidden_count"] == 5

    detail = client.get("/api/problems/two-sum").json()
    assert set(detail["starter_code"].keys()) == {"c", "cpp", "python", "java"}
    assert len(detail["sample_test_cases"]) == 2
    assert detail["hidden_test_count"] == 5


def test_execute_custom_and_verdicts(client: TestClient):
    # Custom input OK
    res = client.post(
        "/api/execute",
        json={
            "problem_slug": "two-sum",
            "language": "python",
            "code": "import sys\nprint(sys.stdin.read().strip())",
            "custom_input": "hello world",
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["verdict"] == "OK"
    assert body["test_results"][0]["actual_output"] == "hello world"

    # Wrong Answer (WA)
    wa = client.post(
        "/api/execute",
        json={
            "problem_slug": "two-sum",
            "language": "python",
            "code": "print('99 99')",
        },
    ).json()
    assert wa["verdict"] == "WA"
    assert wa["passed_count"] == 0

    # Runtime Error (RE)
    re_res = client.post(
        "/api/execute",
        json={
            "problem_slug": "two-sum",
            "language": "python",
            "code": "raise ValueError('boom')",
        },
    ).json()
    assert re_res["verdict"] == "RE"
    assert "ValueError" in re_res["test_results"][0]["stderr"]

    # Time Limit Exceeded (TLE)
    tle_res = client.post(
        "/api/execute",
        json={
            "problem_slug": "two-sum",
            "language": "python",
            "code": "while True:\n    pass\n",
        },
    ).json()
    assert tle_res["verdict"] == "TLE"
    assert tle_res["test_results"][0]["execution_time_ms"] >= 1900.0


REFERENCE_PYTHON_SOLUTIONS = {
    "two-sum": """
import sys
data = sys.stdin.read().split()
n = int(data[0])
nums = [int(x) for x in data[1:1+n]]
target = int(data[1+n])
seen = {}
for i, v in enumerate(nums):
    need = target - v
    if need in seen:
        print(seen[need], i)
        break
    seen[v] = i
""",
    "valid-parentheses": """
import sys
s = sys.stdin.read().strip()
pairs = {')': '(', ']': '[', '}': '{'}
st = []
ok = True
for ch in s:
    if ch in '([{':
        st.append(ch)
    elif not st or st[-1] != pairs.get(ch):
        ok = False
        break
    else:
        st.pop()
print('true' if ok and not st else 'false')
""",
    "longest-substring-without-repeating-characters": """
import sys
s = sys.stdin.read().strip()
last = {}
left = 0
best = 0
for right, ch in enumerate(s):
    if ch in last and last[ch] >= left:
        left = last[ch] + 1
    last[ch] = right
    best = max(best, right - left + 1)
print(best)
""",
    "merge-intervals": """
import sys
data = sys.stdin.read().split()
n = int(data[0])
intervals = sorted((int(data[1+2*i]), int(data[2+2*i])) for i in range(n))
merged = []
for s, e in intervals:
    if not merged or s > merged[-1][1]:
        merged.append([s, e])
    else:
        merged[-1][1] = max(merged[-1][1], e)
for s, e in merged:
    print(s, e)
""",
    "coin-change": """
import sys
data = sys.stdin.read().split()
n, amount = int(data[0]), int(data[1])
coins = [int(x) for x in data[2:2+n]]
INF = amount + 1
dp = [INF] * (amount + 1)
dp[0] = 0
for a in range(1, amount + 1):
    for c in coins:
        if c <= a and dp[a - c] + 1 < dp[a]:
            dp[a] = dp[a - c] + 1
print(dp[amount] if dp[amount] <= amount else -1)
""",
    "word-ladder": """
from collections import deque
import sys
data = sys.stdin.read().split()
begin_w, end_w, n = data[0], data[1], int(data[2])
word_set = set(data[3:3+n])
if end_w not in word_set:
    print(0)
else:
    q = deque([(begin_w, 1)])
    visited = {begin_w}
    ans = 0
    while q:
        w, d = q.popleft()
        if w == end_w:
            ans = d
            break
        for i in range(len(w)):
            for c in 'abcdefghijklmnopqrstuvwxyz':
                nw = w[:i] + c + w[i+1:]
                if nw in word_set and nw not in visited:
                    visited.add(nw)
                    q.append((nw, d + 1))
    print(ans)
""",
}


@pytest.mark.parametrize("slug,code", list(REFERENCE_PYTHON_SOLUTIONS.items()))
def test_submit_all_six_problems_ac(client: TestClient, slug: str, code: str):
    res = client.post(
        "/api/submit",
        json={
            "username": "pytest_runner",
            "problem_slug": slug,
            "language": "python",
            "code": code,
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["verdict"] == "AC", f"{slug} failed: {body}"
    assert body["passed_count"] == 7
    assert body["total_count"] == 7
    assert body["submission_uid"]

    # Verify MongoDB/fallback log persisted
    log_res = client.get(f"/api/submissions/{body['submission_uid']}")
    assert log_res.status_code == 200
    assert log_res.json()["verdict"] == "AC"


def test_analytics_and_leaderboard(client: TestClient):
    lb = client.get("/api/leaderboard")
    assert lb.status_code == 200
    rows = lb.json()
    runner = next((r for r in rows if r["username"] == "pytest_runner"), None)
    assert runner is not None
    assert runner["problems_solved"] == 6

    analytics = client.get("/api/analytics/pytest_runner")
    assert analytics.status_code == 200
    adata = analytics.json()
    assert adata["total_solved"] == 6


@pytest.mark.skipif(not shutil.which("gcc"), reason="gcc not installed")
def test_c_execution(client: TestClient):
    res = client.post(
        "/api/execute",
        json={
            "problem_slug": "valid-parentheses",
            "language": "c",
            "code": '#include <stdio.h>\nint main(){ char s[100]; scanf("%s",s); printf("%s\\n", s[0]==\'(\' && s[1]==\')\' ? "true" : "false"); return 0; }',
        },
    )
    assert res.status_code == 200
    assert res.json()["verdict"] in ("AC", "WA")


@pytest.mark.skipif(not shutil.which("g++"), reason="g++ not installed")
def test_cpp_compile_error(client: TestClient):
    res = client.post(
        "/api/execute",
        json={
            "problem_slug": "two-sum",
            "language": "cpp",
            "code": "int main() { broken_syntax }",
        },
    )
    assert res.status_code == 200
    assert res.json()["verdict"] == "CE"
