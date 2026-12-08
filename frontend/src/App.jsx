import React, { useCallback, useEffect, useState } from "react";
import { api } from "./api/client";
import Navbar from "./components/Navbar";
import ProblemSidebar from "./components/ProblemSidebar";
import ProblemPane from "./components/ProblemPane";
import EditorPane from "./components/EditorPane";
import AnalyticsDashboard from "./components/AnalyticsDashboard";
import Leaderboard from "./components/Leaderboard";

const STORAGE_CODE_PREFIX = "codepulse_code_";
const STORAGE_USER_KEY = "codepulse_active_user";

function getDraftKey(slug, lang) {
  return `${STORAGE_CODE_PREFIX}${slug}_${lang}`;
}

export default function App() {
  const [activeView, setActiveView] = useState("workspace");
  const [username, setUsername] = useState(
    () => localStorage.getItem(STORAGE_USER_KEY) || "developer"
  );
  const [health, setHealth] = useState(null);

  const [problems, setProblems] = useState([]);
  const [selectedSlug, setSelectedSlug] = useState("two-sum");
  const [problemDetail, setProblemDetail] = useState(null);
  const [loadingProblem, setLoadingProblem] = useState(false);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);

  const [language, setLanguage] = useState("python");
  const [code, setCode] = useState("");
  const [customInput, setCustomInput] = useState("");
  const [consoleTab, setConsoleTab] = useState("verdict");

  const [running, setRunning] = useState(false);
  const [judgeResult, setJudgeResult] = useState(null);
  const [judgeError, setJudgeError] = useState("");

  const refreshHealth = useCallback(async () => {
    try {
      const h = await api.getHealth();
      setHealth(h);
    } catch {
      setHealth(null);
    }
  }, []);

  const refreshProblems = useCallback(
    async (userHandle) => {
      try {
        const list = await api.listProblems(userHandle);
        setProblems(list);
      } catch (err) {
        console.error("Failed loading problem list:", err);
      }
    },
    []
  );

  const loadProblemDetail = useCallback(
    async (slug, userHandle, activeLang) => {
      setLoadingProblem(true);
      setJudgeResult(null);
      setJudgeError("");
      try {
        const detail = await api.getProblem(slug, userHandle);
        setProblemDetail(detail);

        const saved = localStorage.getItem(getDraftKey(slug, activeLang));
        const starter = detail.starter_code?.[activeLang] || "";
        setCode(saved !== null ? saved : starter);

        const firstSample = detail.sample_test_cases?.[0]?.input || "";
        setCustomInput(firstSample);
      } catch (err) {
        setJudgeError(err.message || "Failed to load problem.");
      } finally {
        setLoadingProblem(false);
      }
    },
    []
  );

  useEffect(() => {
    refreshHealth();
    refreshProblems(username);
    loadProblemDetail(selectedSlug, username, language);
  }, []);

  const handleSelectProblem = (slug) => {
    setSelectedSlug(slug);
    setActiveView("workspace");
    loadProblemDetail(slug, username, language);
  };

  const handleLanguageChange = (nextLang) => {
    setLanguage(nextLang);
    if (problemDetail) {
      const saved = localStorage.getItem(getDraftKey(problemDetail.slug, nextLang));
      const starter = problemDetail.starter_code?.[nextLang] || "";
      setCode(saved !== null ? saved : starter);
    }
  };

  const handleCodeChange = (nextCode) => {
    setCode(nextCode);
    if (problemDetail) {
      localStorage.setItem(getDraftKey(problemDetail.slug, language), nextCode);
    }
  };

  const handleResetTemplate = () => {
    if (!problemDetail) return;
    const starter = problemDetail.starter_code?.[language] || "";
    localStorage.removeItem(getDraftKey(problemDetail.slug, language));
    setCode(starter);
  };

  const handleSwitchUser = async (rawHandle) => {
    try {
      const user = await api.switchUser(rawHandle, rawHandle);
      localStorage.setItem(STORAGE_USER_KEY, user.username);
      setUsername(user.username);
      await refreshProblems(user.username);
      await loadProblemDetail(selectedSlug, user.username, language);
    } catch (err) {
      console.error("Failed switching user:", err);
    }
  };

  const handleRunSamples = async () => {
    if (!problemDetail) return;
    setRunning(true);
    setConsoleTab("verdict");
    setJudgeError("");
    try {
      const res = await api.executeCode({
        problemSlug: problemDetail.slug,
        language,
        code,
        customInput: null,
      });
      setJudgeResult(res);
    } catch (err) {
      setJudgeError(err.message || "Execution failed.");
    } finally {
      setRunning(false);
    }
  };

  const handleRunCustom = async () => {
    if (!problemDetail) return;
    setRunning(true);
    setConsoleTab("verdict");
    setJudgeError("");
    try {
      const res = await api.executeCode({
        problemSlug: problemDetail.slug,
        language,
        code,
        customInput,
      });
      setJudgeResult(res);
    } catch (err) {
      setJudgeError(err.message || "Custom execution failed.");
    } finally {
      setRunning(false);
    }
  };

  const handleSubmit = async () => {
    if (!problemDetail) return;
    setRunning(true);
    setConsoleTab("verdict");
    setJudgeError("");
    try {
      const res = await api.submitCode({
        username,
        problemSlug: problemDetail.slug,
        language,
        code,
      });
      setJudgeResult(res);
      await refreshProblems(username);
      if (res.verdict === "AC") {
        setProblemDetail((prev) => (prev ? { ...prev, solved: true } : prev));
      }
    } catch (err) {
      setJudgeError(err.message || "Submission failed.");
    } finally {
      setRunning(false);
    }
  };

  const handleUseAsCustomInput = (text) => {
    setCustomInput(text);
    setConsoleTab("custom");
  };

  const toolchainAvailable = health?.toolchains?.[language]?.available;

  return (
    <div className="app-shell">
      <Navbar
        activeView={activeView}
        setActiveView={setActiveView}
        username={username}
        onSwitchUser={handleSwitchUser}
        health={health}
      />

      {activeView === "workspace" && (
        <main className={`workspace-layout ${sidebarCollapsed ? "sidebar-collapsed" : ""}`}>
          <ProblemSidebar
            problems={problems}
            selectedSlug={selectedSlug}
            onSelect={handleSelectProblem}
            collapsed={sidebarCollapsed}
            onToggleCollapse={() => setSidebarCollapsed((c) => !c)}
          />

          <ProblemPane
            problem={problemDetail}
            loading={loadingProblem}
            onUseAsCustomInput={handleUseAsCustomInput}
          />

          <EditorPane
            language={language}
            onLanguageChange={handleLanguageChange}
            code={code}
            onCodeChange={handleCodeChange}
            onResetTemplate={handleResetTemplate}
            customInput={customInput}
            onCustomInputChange={setCustomInput}
            consoleTab={consoleTab}
            setConsoleTab={setConsoleTab}
            onRunSamples={handleRunSamples}
            onRunCustom={handleRunCustom}
            onSubmit={handleSubmit}
            running={running}
            result={judgeResult}
            error={judgeError}
            toolchainAvailable={toolchainAvailable}
          />
        </main>
      )}

      {activeView === "analytics" && (
        <AnalyticsDashboard
          username={username}
          onOpenProblem={handleSelectProblem}
        />
      )}

      {activeView === "leaderboard" && (
        <Leaderboard currentUsername={username} />
      )}
    </div>
  );
}
