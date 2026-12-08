"""Problem catalog REST endpoints."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.mongo_db import document_store
from app.db.sqlite_db import get_db, get_solved_slugs_for_user
from app.schemas.models import ProblemDetailOut, ProblemSummaryOut

router = APIRouter(prefix="/api/problems", tags=["problems"])


@router.get("", response_model=List[ProblemSummaryOut])
async def list_problems(
    username: str = Query(default="developer"),
    db: Session = Depends(get_db),
):
    """List all seeded DSA problems with solved status for the requested user."""
    problems = await document_store.list_problems()
    solved_set = set(get_solved_slugs_for_user(db, username))
    return [
        ProblemSummaryOut(
            order=p["order"],
            slug=p["slug"],
            title=p["title"],
            difficulty=p["difficulty"],
            tags=p.get("tags", []),
            solved=p["slug"] in solved_set,
            sample_count=len(p.get("sample_test_cases", [])),
            hidden_count=len(p.get("hidden_test_cases", [])),
        )
        for p in problems
    ]


@router.get("/{slug}", response_model=ProblemDetailOut)
async def get_problem_detail(
    slug: str,
    username: str = Query(default="developer"),
    db: Session = Depends(get_db),
):
    """Fetch complete problem statement, samples, constraints, and 4-language starter templates."""
    problem = await document_store.get_problem(slug)
    if not problem:
        raise HTTPException(status_code=404, detail=f"Problem '{slug}' not found.")

    solved_set = set(get_solved_slugs_for_user(db, username))
    return ProblemDetailOut(
        order=problem["order"],
        slug=problem["slug"],
        title=problem["title"],
        difficulty=problem["difficulty"],
        tags=problem.get("tags", []),
        description=problem["description"],
        input_format=problem["input_format"],
        output_format=problem["output_format"],
        constraints=problem.get("constraints", []),
        time_limit_ms=problem.get("time_limit_ms", 2000),
        memory_limit_mb=problem.get("memory_limit_mb", 256),
        sample_test_cases=problem.get("sample_test_cases", []),
        hidden_test_count=len(problem.get("hidden_test_cases", [])),
        starter_code=problem.get("starter_code", {}),
        solved=problem["slug"] in solved_set,
    )
