"""SQLite relational database layer powered by SQLAlchemy."""

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from sqlalchemy import DateTime, Float, Integer, String, create_engine, func
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

from app.config import get_settings


class Base(DeclarativeBase):
    """Base declarative class for SQLAlchemy ORM models."""


class User(Base):
    """Registered CodePulse competitor/user."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    display_name: Mapped[str] = mapped_column(String(100), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )


class SubmissionStat(Base):
    """Structured execution & verdict telemetry stored in SQLite for fast analytics/leaderboard."""

    __tablename__ = "submission_stats"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    submission_uid: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    username: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    problem_slug: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    problem_title: Mapped[str] = mapped_column(String(200), nullable=False)
    difficulty: Mapped[str] = mapped_column(String(16), index=True, nullable=False)
    language: Mapped[str] = mapped_column(String(16), index=True, nullable=False)
    verdict: Mapped[str] = mapped_column(String(16), index=True, nullable=False)
    runtime_ms: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    memory_kb: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    passed_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )


settings = get_settings()


def _prepare_sqlite_path(sqlite_url: str) -> None:
    if sqlite_url.startswith("sqlite:///"):
        raw_path = sqlite_url.replace("sqlite:///", "", 1)
        if raw_path and raw_path != ":memory:":
            Path(raw_path).resolve().parent.mkdir(parents=True, exist_ok=True)


_prepare_sqlite_path(settings.sqlite_url)

engine = create_engine(
    settings.sqlite_url,
    connect_args={"check_same_thread": False} if settings.sqlite_url.startswith("sqlite") else {},
    future=True,
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def init_sqlite() -> None:
    """Create SQLite tables if they do not already exist."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """FastAPI dependency that yields a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def normalize_username(username: str) -> str:
    cleaned = "".join(ch for ch in username.strip().lower() if ch.isalnum() or ch in ("_", "-"))
    return cleaned[:40] or "developer"


def ensure_user(db: Session, username: str, display_name: Optional[str] = None) -> User:
    norm = normalize_username(username)
    user = db.query(User).filter(User.username == norm).first()
    if user is None:
        user = User(username=norm, display_name=(display_name or username.strip() or norm)[:100])
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


def record_submission_stat(
    db: Session,
    *,
    submission_uid: str,
    username: str,
    problem_slug: str,
    problem_title: str,
    difficulty: str,
    language: str,
    verdict: str,
    runtime_ms: float,
    memory_kb: float,
    passed_count: int,
    total_count: int,
    created_at: Optional[datetime] = None,
) -> SubmissionStat:
    ensure_user(db, username)
    stat = SubmissionStat(
        submission_uid=submission_uid,
        username=normalize_username(username),
        problem_slug=problem_slug,
        problem_title=problem_title,
        difficulty=difficulty,
        language=language,
        verdict=verdict,
        runtime_ms=round(float(runtime_ms), 2),
        memory_kb=round(float(memory_kb), 2),
        passed_count=passed_count,
        total_count=total_count,
        created_at=created_at or datetime.now(timezone.utc),
    )
    db.add(stat)
    db.commit()
    db.refresh(stat)
    return stat


def get_solved_slugs_for_user(db: Session, username: str) -> List[str]:
    norm = normalize_username(username)
    rows = (
        db.query(SubmissionStat.problem_slug)
        .filter(SubmissionStat.username == norm, SubmissionStat.verdict == "AC")
        .distinct()
        .all()
    )
    return [row[0] for row in rows]


def get_leaderboard_rows(db: Session) -> List[Dict[str, Any]]:
    """Compute SQL-backed leaderboard ranked by problems solved and average runtime."""
    users = db.query(User).all()
    stats = db.query(SubmissionStat).all()

    by_user: Dict[str, List[SubmissionStat]] = {u.username: [] for u in users}
    display_map: Dict[str, str] = {u.username: u.display_name for u in users}
    for s in stats:
        by_user.setdefault(s.username, []).append(s)
        display_map.setdefault(s.username, s.username)

    rows: List[Dict[str, Any]] = []
    for uname, user_stats in by_user.items():
        if not user_stats and uname == "developer":
            # Include active default user even before first submission if desired, or only users with submissions?
            # Showing users with >=1 submission keeps leaderboard meaningful, while active user appears as soon as they submit.
            pass
        solved_by_diff: Dict[str, set] = {"Easy": set(), "Medium": set(), "Hard": set()}
        ac_runtimes: List[float] = []
        ac_memories: List[float] = []
        ac_count = 0
        last_active: Optional[datetime] = None

        for st in user_stats:
            if last_active is None or st.created_at > last_active:
                last_active = st.created_at
            if st.verdict == "AC":
                ac_count += 1
                solved_by_diff.setdefault(st.difficulty, set()).add(st.problem_slug)
                ac_runtimes.append(st.runtime_ms)
                ac_memories.append(st.memory_kb)

        solved_total = sum(len(s) for s in solved_by_diff.values())
        total_subs = len(user_stats)
        avg_runtime = round(sum(ac_runtimes) / len(ac_runtimes), 2) if ac_runtimes else 0.0
        avg_memory = round(sum(ac_memories) / len(ac_memories), 2) if ac_memories else 0.0
        acceptance_rate = round((ac_count / total_subs) * 100.0, 1) if total_subs > 0 else 0.0

        rows.append(
            {
                "username": uname,
                "display_name": display_map.get(uname, uname),
                "problems_solved": solved_total,
                "easy_solved": len(solved_by_diff.get("Easy", set())),
                "medium_solved": len(solved_by_diff.get("Medium", set())),
                "hard_solved": len(solved_by_diff.get("Hard", set())),
                "total_submissions": total_subs,
                "ac_submissions": ac_count,
                "acceptance_rate": acceptance_rate,
                "avg_runtime_ms": avg_runtime,
                "avg_memory_kb": avg_memory,
                "last_active": last_active.isoformat() if last_active else None,
            }
        )

    rows.sort(
        key=lambda r: (
            -r["problems_solved"],
            r["avg_runtime_ms"] if r["problems_solved"] > 0 else float("inf"),
            -r["acceptance_rate"],
            r["username"],
        )
    )
    for idx, row in enumerate(rows, start=1):
        row["rank"] = idx
    return rows


def get_analytics_summary(
    db: Session,
    username: Optional[str],
    difficulty_totals: Dict[str, int],
) -> Dict[str, Any]:
    """Build analytics payload for either a specific user or global platform (when username is None/'all')."""
    query = db.query(SubmissionStat)
    scope = "global"
    if username and username.lower() != "all":
        norm = normalize_username(username)
        query = query.filter(SubmissionStat.username == norm)
        scope = norm

    stats = query.order_by(SubmissionStat.created_at.desc()).all()

    solved_by_diff: Dict[str, set] = {"Easy": set(), "Medium": set(), "Hard": set()}
    verdict_counts: Dict[str, int] = {"AC": 0, "WA": 0, "TLE": 0, "RE": 0, "CE": 0}
    lang_buckets: Dict[str, Dict[str, Any]] = {
        lang: {"language": lang, "runtimes": [], "memories": [], "total_runs": 0, "ac_runs": 0}
        for lang in ("c", "cpp", "python", "java")
    }

    for st in stats:
        verdict_counts[st.verdict] = verdict_counts.get(st.verdict, 0) + 1
        if st.verdict == "AC":
            solved_by_diff.setdefault(st.difficulty, set()).add(st.problem_slug)

        bucket = lang_buckets.setdefault(
            st.language,
            {"language": st.language, "runtimes": [], "memories": [], "total_runs": 0, "ac_runs": 0},
        )
        bucket["total_runs"] += 1
        if st.verdict != "CE":
            bucket["runtimes"].append(st.runtime_ms)
            bucket["memories"].append(st.memory_kb)
        if st.verdict == "AC":
            bucket["ac_runs"] += 1

    solved_breakdown = []
    total_solved = 0
    for diff in ("Easy", "Medium", "Hard"):
        solved_cnt = len(solved_by_diff.get(diff, set()))
        total_solved += solved_cnt
        solved_breakdown.append(
            {
                "difficulty": diff,
                "solved": solved_cnt,
                "total": difficulty_totals.get(diff, 0),
            }
        )

    verdict_distribution = [
        {"verdict": v, "count": verdict_counts.get(v, 0)}
        for v in ("AC", "WA", "TLE", "RE", "CE")
    ]

    language_labels = {"c": "C", "cpp": "C++", "python": "Python", "java": "Java"}
    language_comparison = []
    for lang in ("c", "cpp", "python", "java"):
        b = lang_buckets[lang]
        avg_rt = round(sum(b["runtimes"]) / len(b["runtimes"]), 2) if b["runtimes"] else 0.0
        avg_mem = round(sum(b["memories"]) / len(b["memories"]), 2) if b["memories"] else 0.0
        language_comparison.append(
            {
                "language": lang,
                "label": language_labels[lang],
                "avg_runtime_ms": avg_rt,
                "avg_memory_kb": avg_mem,
                "total_runs": b["total_runs"],
                "ac_runs": b["ac_runs"],
            }
        )

    recent_submissions = [
        {
            "submission_uid": st.submission_uid,
            "username": st.username,
            "problem_slug": st.problem_slug,
            "problem_title": st.problem_title,
            "difficulty": st.difficulty,
            "language": st.language,
            "verdict": st.verdict,
            "runtime_ms": st.runtime_ms,
            "memory_kb": st.memory_kb,
            "passed_count": st.passed_count,
            "total_count": st.total_count,
            "created_at": st.created_at.isoformat(),
        }
        for st in stats[:20]
    ]

    total_submissions = len(stats)
    ac_total = verdict_counts.get("AC", 0)

    return {
        "scope": scope,
        "total_solved": total_solved,
        "total_problems": sum(difficulty_totals.values()),
        "total_submissions": total_submissions,
        "acceptance_rate": round((ac_total / total_submissions) * 100.0, 1) if total_submissions else 0.0,
        "solved_by_difficulty": solved_breakdown,
        "verdict_distribution": verdict_distribution,
        "language_comparison": language_comparison,
        "recent_submissions": recent_submissions,
    }


def seed_initial_users_and_stats(db: Session) -> None:
    """Seed initial demo leaderboard competitors only on first boot when DB has no users."""
    existing_count = db.query(func.count(User.id)).scalar() or 0
    if existing_count > 0:
        return

    ensure_user(db, "developer", "Developer")

    demo_records = [
        ("ada_lovelace", "Ada Lovelace", "two-sum", "Two Sum", "Easy", "python", "AC", 34.2, 14280.0, 7, 7),
        ("ada_lovelace", "Ada Lovelace", "valid-parentheses", "Valid Parentheses", "Easy", "python", "AC", 29.8, 13940.0, 7, 7),
        ("ada_lovelace", "Ada Lovelace", "longest-substring-without-repeating-characters", "Longest Substring Without Repeating Characters", "Medium", "cpp", "AC", 6.4, 3420.0, 7, 7),
        ("ada_lovelace", "Ada Lovelace", "merge-intervals", "Merge Intervals", "Medium", "cpp", "AC", 8.1, 3680.0, 7, 7),
        ("ada_lovelace", "Ada Lovelace", "coin-change", "Coin Change", "Medium", "java", "AC", 58.4, 38400.0, 7, 7),
        ("ada_lovelace", "Ada Lovelace", "word-ladder", "Word Ladder", "Hard", "cpp", "AC", 14.2, 4920.0, 7, 7),
        ("ada_lovelace", "Ada Lovelace", "word-ladder", "Word Ladder", "Hard", "python", "TLE", 2000.0, 22400.0, 5, 7),

        ("linus_torvalds", "Linus Torvalds", "two-sum", "Two Sum", "Easy", "c", "AC", 3.1, 2140.0, 7, 7),
        ("linus_torvalds", "Linus Torvalds", "valid-parentheses", "Valid Parentheses", "Easy", "c", "AC", 2.4, 1980.0, 7, 7),
        ("linus_torvalds", "Linus Torvalds", "merge-intervals", "Merge Intervals", "Medium", "c", "AC", 4.9, 2560.0, 7, 7),
        ("linus_torvalds", "Linus Torvalds", "coin-change", "Coin Change", "Medium", "cpp", "AC", 5.8, 3210.0, 7, 7),
        ("linus_torvalds", "Linus Torvalds", "longest-substring-without-repeating-characters", "Longest Substring Without Repeating Characters", "Medium", "c", "WA", 2.9, 2048.0, 4, 7),

        ("grace_hopper", "Grace Hopper", "two-sum", "Two Sum", "Easy", "java", "AC", 49.5, 36200.0, 7, 7),
        ("grace_hopper", "Grace Hopper", "valid-parentheses", "Valid Parentheses", "Easy", "java", "AC", 44.1, 35800.0, 7, 7),
        ("grace_hopper", "Grace Hopper", "longest-substring-without-repeating-characters", "Longest Substring Without Repeating Characters", "Medium", "python", "AC", 38.7, 14600.0, 7, 7),
        ("grace_hopper", "Grace Hopper", "coin-change", "Coin Change", "Medium", "python", "WA", 35.1, 14320.0, 5, 7),

        ("alan_turing", "Alan Turing", "two-sum", "Two Sum", "Easy", "cpp", "AC", 5.2, 3120.0, 7, 7),
        ("alan_turing", "Alan Turing", "valid-parentheses", "Valid Parentheses", "Easy", "python", "AC", 31.4, 14100.0, 7, 7),
        ("alan_turing", "Alan Turing", "word-ladder", "Word Ladder", "Hard", "python", "RE", 18.9, 15200.0, 2, 7),
    ]

    for idx, rec in enumerate(demo_records, start=1):
        uname, dname, slug, title, diff, lang, verdict, rt, mem, passed, total = rec
        ensure_user(db, uname, dname)
        db.add(
            SubmissionStat(
                submission_uid=f"seed-sub-{idx:03d}",
                username=uname,
                problem_slug=slug,
                problem_title=title,
                difficulty=diff,
                language=lang,
                verdict=verdict,
                runtime_ms=rt,
                memory_kb=mem,
                passed_count=passed,
                total_count=total,
            )
        )
    db.commit()
