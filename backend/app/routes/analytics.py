"""Analytics, leaderboard, and user profile endpoints."""

from typing import Dict
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.mongo_db import document_store
from app.db.sqlite_db import (
    User,
    ensure_user,
    get_analytics_summary,
    get_db,
    get_leaderboard_rows,
)
from app.schemas.models import UserCreateRequest, UserOut

router = APIRouter(prefix="/api", tags=["analytics"])


@router.get("/leaderboard")
async def read_leaderboard(db: Session = Depends(get_db)):
    """Return live SQL-backed leaderboard ranked by solved count and average runtime."""
    return get_leaderboard_rows(db)


@router.get("/analytics/{username}")
async def read_analytics(username: str, db: Session = Depends(get_db)):
    """Return solved-by-difficulty, verdict pie data, language runtime metrics, and recent runs."""
    problems = await document_store.list_problems()
    difficulty_totals: Dict[str, int] = {"Easy": 0, "Medium": 0, "Hard": 0}
    for p in problems:
        diff = p.get("difficulty", "Easy")
        difficulty_totals[diff] = difficulty_totals.get(diff, 0) + 1

    return get_analytics_summary(db, username=username, difficulty_totals=difficulty_totals)


@router.get("/users")
async def list_users(db: Session = Depends(get_db)):
    """List registered user handles."""
    users = db.query(User).order_by(User.created_at.asc()).all()
    return [{"username": u.username, "display_name": u.display_name} for u in users]


@router.post("/users", response_model=UserOut)
async def register_or_switch_user(payload: UserCreateRequest, db: Session = Depends(get_db)):
    """Create or retrieve a user handle for leaderboard tracking."""
    user = ensure_user(db, payload.username, payload.display_name)
    return UserOut(username=user.username, display_name=user.display_name)
