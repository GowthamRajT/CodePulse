# CodePulse

**CodePulse** is a full-stack online coding judge and algorithmic performance tracking web application supporting **C**, **C++**, **Python**, and **Java**.

## Architecture & Tech Stack

- **Frontend (`/frontend`)**: React 18 (Vite), HTML5, CSS3, ES6+, `@monaco-editor/react` (Monaco code editor), `recharts` (analytics charts), `lucide-react`.
- **Backend (`/backend`)**: Python, FastAPI, Uvicorn, isolated subprocess sandbox (`tempfile` + `psutil`) with strict **2.0s per-test-case TLE** and **256 MB memory** enforcement.
- **Databases**:
  - **SQLite (`SQLAlchemy`)**: Users, ranked leaderboard metrics, execution runtime (ms), peak memory (KB), and verdict statistics.
  - **MongoDB (`Motor` / `PyMongo`) with automatic JSON/in-memory fallback**: Problem descriptions, constraints, 2 sample + 5 hidden test cases per problem, 4-language starter templates, and full submission code logs (`backend/data/mongo_fallback.json` is used automatically if local MongoDB is not running).

## Folder Structure

```text
CodePulse/
├── README.md
├── backend/
│   ├── .env.example
│   ├── requirements.txt
│   ├── app/
│   │   ├── config.py
│   │   ├── main.py
│   │   ├── db/
│   │   │   ├── sqlite_db.py
│   │   │   └── mongo_db.py
│   │   ├── engine/
│   │   │   └── executor.py
│   │   ├── routes/
│   │   │   ├── problems.py
│   │   │   ├── judge.py
│   │   │   └── analytics.py
│   │   ├── schemas/
│   │   │   └── models.py
│   │   └── seed/
│   │       └── problems_seed.py
│   └── tests/
│       └── test_api.py
└── frontend/
    ├── .env.example
    ├── index.html
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── App.jsx
        ├── index.css
        ├── main.jsx
        ├── api/
        │   └── client.js
        └── components/
            ├── Navbar.jsx
            ├── ProblemSidebar.jsx
            ├── ProblemPane.jsx
            ├── EditorPane.jsx
            ├── VerdictPanel.jsx
            ├── AnalyticsDashboard.jsx
            └── Leaderboard.jsx
```

---

## Prerequisites (Windows 10 / 11)

Install the required runtimes and compilers and ensure they are added to your Windows `PATH`:

1. **Python 3.11+**:
   ```powershell
   winget install Python.Python.3.12
   ```
2. **Node.js 20 LTS (includes `npm`)**:
   ```powershell
   winget install OpenJS.NodeJS.LTS
   ```
3. **C / C++ Compilers (`gcc` & `g++` via MSYS2 MinGW-w64)**:
   ```powershell
   winget install MSYS2.MSYS2
   ```
   Open the **MSYS2 MINGW64** terminal and install the toolchain:
   ```bash
   pacman -Syu --noconfirm
   pacman -S --noconfirm mingw-w64-x86_64-gcc
   ```
   Add `C:\msys64\mingw64\bin` to your Windows `PATH`.
4. **Java Development Kit (`javac` & `java`, JDK 17+)**:
   ```powershell
   winget install EclipseAdoptium.Temurin.21.JDK
   ```
5. **MongoDB (Optional)**:
   If MongoDB Community Server is running at `mongodb://localhost:27017`, CodePulse uses it automatically. Otherwise, it seamlessly uses the built-in JSON/in-memory store (`backend/data/mongo_fallback.json`).

Verify all tools in a fresh PowerShell window:
```powershell
python --version
node --version
npm --version
gcc --version
g++ --version
javac -version
java -version
```

---

## Environment Variables

### Backend (`backend/.env`)
Copy `backend\.env.example` to `backend\.env` (all values have sensible defaults):

```ini
APP_HOST=0.0.0.0
APP_PORT=8000
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173

SQLITE_URL=sqlite:///./data/codepulse.db

MONGO_URI=mongodb://localhost:27017
MONGO_DB_NAME=codepulse
MONGO_FALLBACK_PATH=./data/mongo_fallback.json

EXEC_TIME_LIMIT_SEC=2.0
EXEC_COMPILE_TIMEOUT_SEC=10.0
EXEC_MEMORY_LIMIT_KB=262144
```

### Frontend (`frontend/.env`)
Vite proxies `/api/*` requests to `http://127.0.0.1:8000` automatically during development. To target a different backend URL, copy `frontend\.env.example` to `frontend\.env` and set `VITE_API_BASE_URL`.

---

## Setup & Run Instructions (Windows PowerShell)

### 1. Start the Backend (FastAPI + Uvicorn)
Open PowerShell in `CodePulse\backend`:

```powershell
cd backend
Copy-Item .env.example .env
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend API will be available at `http://localhost:8000` (interactive OpenAPI docs at `http://localhost:8000/docs`).

### 2. Start the Frontend (Vite + React)
Open a second PowerShell window in `CodePulse\frontend`:

```powershell
cd frontend
Copy-Item .env.example .env
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## Running Backend Tests

From `CodePulse\backend` with the virtual environment activated:

```powershell
pytest -v
```

---

## Pre-Seeded DSA Problem Set

| # | Problem | Difficulty | Visible Samples | Hidden Tests |
|---|---------|------------|-----------------|--------------|
| 1 | Two Sum | Easy | 2 | 5 |
| 2 | Valid Parentheses | Easy | 2 | 5 |
| 3 | Longest Substring Without Repeating Characters | Medium | 2 | 5 |
| 4 | Merge Intervals | Medium | 2 | 5 |
| 5 | Coin Change | Medium | 2 | 5 |
| 6 | Word Ladder | Hard | 2 | 5 |

---

## API Overview

- `GET /api/health` — Backend health, active document store mode (`mongodb` or `json_fallback`), and compiler availability.
- `GET /api/problems?username=...` — List seeded problems with user solved status.
- `GET /api/problems/{slug}?username=...` — Fetch problem statement, constraints, samples, and starter templates.
- `POST /api/execute` — Run code against sample test cases or custom `stdin` input (does not mutate stats/leaderboard).
- `POST /api/submit` — Run code against all 7 test cases (2 sample + 5 hidden), persist SQLite telemetry + MongoDB/fallback log.
- `GET /api/submissions` / `GET /api/submissions/{submission_uid}` — Retrieve stored submission logs and source code.
- `GET /api/analytics/{username}` — Solved-by-difficulty, verdict distribution (`AC`, `WA`, `TLE`, `RE`, `CE`), language runtime comparison, and recent submissions (`username=all` for global scope).
- `GET /api/leaderboard` — SQL-backed rankings ordered by problems solved and average AC runtime.
- `POST /api/users` — Switch or create a coder handle.
