import React from "react";
import Editor from "@monaco-editor/react";
import { Play, RotateCcw, Send, Terminal } from "lucide-react";
import VerdictPanel from "./VerdictPanel";

const LANGUAGE_OPTIONS = [
  { id: "cpp", label: "C++ (g++ -O2)", monaco: "cpp" },
  { id: "c", label: "C (gcc)", monaco: "c" },
  { id: "python", label: "Python 3", monaco: "python" },
  { id: "java", label: "Java (JDK)", monaco: "java" },
];

export default function EditorPane({
  language,
  onLanguageChange,
  code,
  onCodeChange,
  onResetTemplate,
  customInput,
  onCustomInputChange,
  consoleTab,
  setConsoleTab,
  onRunSamples,
  onRunCustom,
  onSubmit,
  running,
  result,
  error,
  toolchainAvailable,
}) {
  const monacoLang = LANGUAGE_OPTIONS.find((l) => l.id === language)?.monaco || "python";

  const handleEditorMount = (_editor, monaco) => {
    monaco.editor.defineTheme("codepulse-dark", {
      base: "vs-dark",
      inherit: true,
      rules: [],
      colors: {
        "editor.background": "#0a0d14",
        "editorLineNumber.foreground": "#475569",
        "editor.lineHighlightBackground": "#131926",
      },
    });
    monaco.editor.setTheme("codepulse-dark");
  };

  return (
    <section className="editor-pane">
      <div className="editor-toolbar">
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <select
            className="lang-select"
            value={language}
            onChange={(e) => onLanguageChange(e.target.value)}
            aria-label="Select programming language"
          >
            {LANGUAGE_OPTIONS.map((opt) => (
              <option key={opt.id} value={opt.id}>
                {opt.label}
              </option>
            ))}
          </select>

          {toolchainAvailable === false && (
            <span style={{ fontSize: 11.5, color: "var(--medium)" }}>
              Compiler not detected on server PATH
            </span>
          )}
        </div>

        <div className="editor-actions">
          <button
            type="button"
            className="btn btn-ghost"
            onClick={onResetTemplate}
            disabled={running}
            title="Restore starter template"
          >
            <RotateCcw size={13} /> Reset
          </button>

          <button
            type="button"
            className="btn btn-secondary"
            onClick={onRunSamples}
            disabled={running}
          >
            <Play size={13} /> Run Sample Tests
          </button>

          <button
            type="button"
            className="btn btn-primary"
            onClick={onSubmit}
            disabled={running}
          >
            <Send size={13} /> Submit Solution
          </button>
        </div>
      </div>

      <div className="monaco-wrapper">
        <Editor
          height="100%"
          language={monacoLang}
          value={code}
          onChange={(val) => onCodeChange(val ?? "")}
          onMount={handleEditorMount}
          theme="vs-dark"
          options={{
            fontSize: 13.5,
            fontFamily: "'JetBrains Mono', 'Fira Code', Consolas, monospace",
            minimap: { enabled: false },
            scrollBeyondLastLine: false,
            automaticLayout: true,
            tabSize: 4,
            padding: { top: 12 },
          }}
        />
      </div>

      <div className="console-drawer">
        <div className="console-tabs">
          <div className="console-tab-group">
            <button
              type="button"
              className={`console-tab ${consoleTab === "verdict" ? "active" : ""}`}
              onClick={() => setConsoleTab("verdict")}
            >
              Test Results & Verdict
            </button>
            <button
              type="button"
              className={`console-tab ${consoleTab === "custom" ? "active" : ""}`}
              onClick={() => setConsoleTab("custom")}
            >
              <Terminal size={13} /> Custom Input Console
            </button>
          </div>

          {consoleTab === "custom" && (
            <button
              type="button"
              className="btn btn-secondary"
              style={{ padding: "4px 10px", fontSize: 12 }}
              onClick={onRunCustom}
              disabled={running}
            >
              <Play size={12} /> Run Custom Input
            </button>
          )}
        </div>

        <div className="console-body">
          {consoleTab === "custom" ? (
            <div>
              <div style={{ fontSize: 12, color: "var(--text-secondary)", marginBottom: 6 }}>
                Provide custom <code>stdin</code> input and click <strong>Run Custom Input</strong>:
              </div>
              <textarea
                className="custom-input-textarea"
                value={customInput}
                onChange={(e) => onCustomInputChange(e.target.value)}
                placeholder="Paste stdin input here..."
                spellCheck={false}
              />
            </div>
          ) : (
            <VerdictPanel result={result} running={running} error={error} />
          )}
        </div>
      </div>
    </section>
  );
}
