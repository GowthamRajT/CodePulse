# How to Run CodePulse on Windows

This guide walks you step-by-step through installing the required tools, configuring your environment, verifying the backend test suite, and running **CodePulse** locally on Windows 10/11.

---

## 1. Prerequisites & Toolchain Installation (Windows)

Open **Windows PowerShell** and check which tools are already installed:

```powershell
python --version
pip --version
node -v
npm -v
javac -version
gcc --version
g++ --version
```

### Install Missing Tools via `winget`

If any command above fails or prints *"not recognized"*, install the missing toolchain:

1. **Python 3.12**:
   ```powershell
   winget install Python.Python.3.12
   ```
   > **Tip:** If installing manually from python.org, check **"Add python.exe to PATH"** during setup.

2. **Node.js & npm (for the React + Vite frontend)**:
   ```powershell
   winget install OpenJS.NodeJS.LTS
   ```

3. **Java Development Kit (JDK 17+ for Java code execution)**:
   ```powershell
   winget install EclipseAdoptium.Temurin.21.JDK
   ```

4. **Optional — MSYS2 MinGW-w64 (`gcc` & `g++` for C and C++ execution)**:
   Python and Java work without C/C++ compilers, and the UI lets you run them anytime. To enable C and C++ judging:
   ```powershell
   winget install MSYS2.MSYS2
   ```
   After installation, open the **MSYS2 MINGW64** app from the Start Menu and run:
   ```bash
   pacman -Syu --noconfirm
   pacman -S --noconfirm mingw-w64-x86_64-gcc
   ```
   Then add `C:\msys64\mingw64\bin` to your Windows System or User `PATH`.

### Fix Common Windows `PATH` & PowerShell Policy Issues

- **Refresh `PATH` after installing software:** Close and reopen PowerShell so new environment variables load. If you want to refresh `PATH` inside your current PowerShell window without restarting:
  ```powershell
  $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
  ```
- **Disable the Windows Store `python.exe` alias (if `python --version` opens Microsoft Store):**
  Open **Settings → Apps → Advanced app settings → App execution aliases** and turn **Off** the aliases for `python.exe` and `python3.exe`.
- **Fix PowerShell `npm.ps1 cannot be loaded because running scripts is disabled` error:**
  Run this once in PowerShell:
  ```powershell
  Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
  ```
  (Type `Y` and press Enter if prompted.)

---

## 2. Project Structure Overview

```text
CodePulse/
├── HOW_TO_RUN.md                  # This step-by-step setup & run guide
├── README.md                      # Architecture & API reference
├── backend/
│   ├── .env.example               # Sample backend environment configuration
│   ├── requirements.txt           # FastAPI, Uvicorn, SQLAlchemy, Motor, psutil, pytest
│   ├── data/                      # Auto-created at runtime (SQLite DB + JSON fallback)
│   │   ├── codepulse.db           # SQLite database (users, leaderboard, runtime stats)
│   │   └── mongo_fallback.json    # Automatic JSON store used when MongoDB is offline
│   ├── app/
│   │   ├── main.py                # FastAPI entrypoint, lifespan seeding, CORS, /api/health
│   │   ├── config.py              # Pydantic settings loader
│   │   ├── db/
│   │   │   ├── sqlite_db.py       # SQLAlchemy models & leaderboard/analytics queries
│   │   │   └── mongo_db.py        # Motor async client with automatic JSON fallback
│   │   ├── engine/
│   │   │   └── executor.py        # Isolated temp-dir compiler & runner (2s TLE, KB memory)
│   │   ├── routes/
│   │   │   ├── problems.py        # GET /api/problems & /api/problems/{slug}
│   │   │   ├── judge.py           # POST /api/execute & /api/submit, GET /api/submissions
│   │   │   └── analytics.py       # GET /api/analytics/{user}, /api/leaderboard, POST /api/users
│   │   └── seed/
│   │       └── problems_seed.py   # 6 classic DSA problems (2 sample + 5 hidden tests each)
│   └── tests/
│       └── test_api.py            # Pytest suite verifying verdicts, DBs, and endpoints
└── frontend/
    ├── .env.example               # Optional VITE_API_BASE_URL override
    ├── index.html                 # HTML entry point
    ├── package.json               # React 18, Vite 5, Monaco Editor, Recharts, Lucide icons
    ├── vite.config.js             # Dev server (port 5173) + /api proxy to 127.0.0.1:8000
    └── src/
        ├── App.jsx                # Main split-pane workspace & view router
        ├── api/client.js          # Fetch wrapper for backend REST APIs
        └── components/            # Navbar, ProblemSidebar, ProblemPane, EditorPane,
                                   # VerdictPanel, AnalyticsDashboard, Leaderboard
```

---

## 3. Environment Configuration

CodePulse works out of the box with default settings, and you can optionally create `.env` files from the examples provided.

### Backend (`backend/.env`)
From the `CodePulse` root folder:

```powershell
Copy-Item backend\.env.example backend\.env
```

Default settings inside `backend/.env`:
- `APP_HOST=0.0.0.0` and `APP_PORT=8000`
- `SQLITE_URL=sqlite:///./data/codepulse.db` — SQLite is **created automatically** in `backend/data/codepulse.db` on first startup and pre-seeded with starter leaderboard competitors.
- `MONGO_URI=mongodb://localhost:27017` and `MONGO_FALLBACK_PATH=./data/mongo_fallback.json` — On startup, CodePulse checks for a local MongoDB server for 1.5 seconds. **If MongoDB is not running**, it automatically switches to `json_fallback` mode and stores problem data and full submission logs in `backend/data/mongo_fallback.json`. No manual MongoDB setup is required.
- `EXEC_TIME_LIMIT_SEC=2.0` and `EXEC_MEMORY_LIMIT_KB=262144` (256 MB).

### Frontend (`frontend/.env`)
Optional (only needed if you change the backend port):

```powershell
Copy-Item frontend\.env.example frontend\.env
```

By default, `frontend/vite.config.js` proxies all `/api/*` requests from `http://localhost:5173` straight to `http://127.0.0.1:8000`.

---

## 4. Step-by-Step Local Startup Guide (Two Terminals)

You will run the **Backend** in Terminal 1 and the **Frontend** in Terminal 2.

### Terminal 1 — Backend (FastAPI + Judge Engine)

1. Navigate to the `backend` folder:
   ```powershell
   cd c:\Users\subas\Desktop\CodePulse\backend
   ```
2. *(Optional but recommended)* Create and activate a Python virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Install Python dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Run the automated test suite to verify the sandbox judge engine and APIs:
   ```powershell
   python -m pytest -v
   ```
   > You should see all Python & API tests pass (`test_c_execution` and `test_cpp_compile_error` will automatically show `SKIPPED` if `gcc`/`g++` are not installed).
5. Start the FastAPI server:
   ```powershell
   python -m uvicorn app.main:app --reload
   ```
   - Backend API URL: **http://127.0.0.1:8000**
   - Interactive Swagger API Docs: **http://127.0.0.1:8000/docs**
   - Health check endpoint: **http://127.0.0.1:8000/api/health**

Keep Terminal 1 running.

---

### Terminal 2 — Frontend (React + Vite)

1. Open a **second** PowerShell terminal and navigate to the `frontend` folder:
   ```powershell
   cd c:\Users\subas\Desktop\CodePulse\frontend
   ```
2. Install Node.js packages:
   ```powershell
   npm install
   ```
3. Start the Vite development server:
   ```powershell
   npm run dev
   ```
4. Open your browser to:
   **http://localhost:5173**

---

## 5. End-to-End Verification Checklist

Once both terminals are running and **http://localhost:5173** is open:

1. **Check System Status Pill (Top-Right Navbar)**:
   - Confirm the navbar displays `JSON Fallback + SQLite` (or `MongoDB + SQLite` if MongoDB is running).
   - Hover over the pill to see which local compilers (`C`, `CPP`, `PYTHON`, `JAVA`) were detected on your `PATH`.

2. **Test Running Sample Inputs**:
   - Select **1. Two Sum** from the left sidebar and pick **Python 3** in the editor dropdown.
   - Click **Run Sample Tests** — the starter stub runs and returns `WA` (Wrong Answer) showing Actual vs. Expected output, execution time (`ms`), and peak memory (`KB`).
   - Click **Custom Input Console**, enter `4` / `2 7 11 15` / `9` (or click **Use Input** on Sample #1), and click **Run Custom Input** to verify `OK` execution.

3. **Test All Judge Verdicts (`AC`, `WA`, `TLE`, `RE`, `CE`)**:
   - **`AC` (Accepted)**: Paste a working Two Sum solution in Python, Java (`public class Main`), C, or C++ and click **Submit Solution**. Confirm all `7/7` test cases pass (2 sample + 5 hidden) and the problem gains a green checkmark in the sidebar.
     - Example Python solution for Two Sum:
       ```python
       import sys

       def solve(nums: list[int], target: int) -> tuple[int, int]:
           seen = {}
           for i, v in enumerate(nums):
               if target - v in seen:
                   return (seen[target - v], i)
               seen[v] = i
           return (-1, -1)

       def main() -> None:
           data = sys.stdin.read().split()
           if not data:
               return
           n = int(data[0])
           nums = [int(x) for x in data[1 : 1 + n]]
           target = int(data[1 + n])
           i, j = solve(nums, target)
           print(i, j)

       if __name__ == "__main__":
           main()
       ```
   - **`WA` (Wrong Answer)**: Print incorrect values (e.g., `print(-1, -1)`).
   - **`TLE` (Time Limit Exceeded)**: Add `while True: pass` in Python — the engine kills the process after `2.0s` (`2000 ms`) and reports `TLE`.
   - **`RE` (Runtime Error)**: Raise an exception (`1 / 0`) or return a non-zero exit code to see captured `stderr`.
   - **`CE` (Compilation Error)**: Switch to **Java** (or **C/C++** if installed) and introduce a syntax typo (e.g., missing `;`) to see compiler diagnostics.

4. **Inspect Analytics Dashboard & Leaderboard**:
   - Click **Analytics** in the top navigation bar.
   - Toggle between **@developer** (your active handle) and **Platform Global** to view:
     - Solved count progress bars by difficulty (`Easy`, `Medium`, `Hard`)
     - Verdict Distribution Pie Chart (`AC`, `WA`, `TLE`, `RE`)
     - Average Runtime Across Languages Bar Chart (`C`, `C++`, `Python`, `Java`)
     - Recent Submissions table (click **View** on any live submission to inspect its source code)
   - Click **Leaderboard** in the top navigation bar to view live SQLite rankings sorted by problems solved and lowest average AC runtime.

---

## 6. Troubleshooting Common Windows Errors

| Error / Symptom | Cause | Solution |
|---|---|---|
| `ModuleNotFoundError: No module named 'app'` | `uvicorn` or `pytest` was launched from `CodePulse\` instead of `CodePulse\backend\` | Always `cd backend` first, then run `python -m uvicorn app.main:app --reload` or `python -m pytest -v`. |
| `'pip' is not recognized` or `'uvicorn' is not recognized` | Python Scripts directory isn't on `PATH` | Prefix commands with `python -m`: use `python -m pip install -r requirements.txt`, `python -m pytest -v`, and `python -m uvicorn app.main:app --reload`. |
| `'npm' is not recognized` or `npm.ps1 cannot be loaded` | Node.js not in `PATH` or PowerShell blocks `.ps1` scripts | Reopen PowerShell after Node install, and run `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`. |
| Port `8000` or `5173` already in use (`WinError 10048`) | Another process is listening on that port | Find & stop the process, or use a different port: `python -m uvicorn app.main:app --port 8001` (update `frontend/vite.config.js` proxy target to `8001`) or `npm run dev -- --port 5174`. |
| `test_c_execution` / `test_cpp_compile_error` `SKIPPED` in `pytest` | `gcc` and `g++` are not installed or not on `PATH` | Expected behavior when MinGW/GCC is absent. Python and Java still work; install MSYS2 MinGW-w64 and add `C:\msys64\mingw64\bin` to `PATH` to enable C/C++. |
| `Compiler 'gcc' not found in system PATH` in UI | Running C/C++ without MinGW-w64 on `PATH` | Install MSYS2 (`mingw-w64-x86_64-gcc`), add `C:\msys64\mingw64\bin` to `PATH`, and restart Terminal 1 (`uvicorn`). |
| Frontend shows network error when loading problems | Backend server in Terminal 1 isn't running | Confirm Terminal 1 is running `uvicorn` on `http://127.0.0.1:8000` and check `http://127.0.0.1:8000/api/health`. |
