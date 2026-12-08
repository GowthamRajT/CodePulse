"""Pydantic v2 request and response schemas for CodePulse APIs."""

from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field

LanguageType = Literal["c", "cpp", "python", "java"]


class SampleTestCaseOut(BaseModel):
    input: str
    output: str
    explanation: Optional[str] = None


class ProblemSummaryOut(BaseModel):
    order: int
    slug: str
    title: str
    difficulty: Literal["Easy", "Medium", "Hard"]
    tags: List[str]
    solved: bool = False
    sample_count: int
    hidden_count: int


class ProblemDetailOut(BaseModel):
    order: int
    slug: str
    title: str
    difficulty: Literal["Easy", "Medium", "Hard"]
    tags: List[str]
    description: str
    input_format: str
    output_format: str
    constraints: List[str]
    time_limit_ms: int
    memory_limit_mb: int
    sample_test_cases: List[SampleTestCaseOut]
    hidden_test_count: int
    starter_code: Dict[str, str]
    solved: bool = False


class ExecuteRequest(BaseModel):
    problem_slug: str = Field(..., min_length=1, max_length=128)
    language: LanguageType
    code: str = Field(..., max_length=100000)
    custom_input: Optional[str] = Field(default=None, max_length=50000)


class SubmitRequest(BaseModel):
    username: str = Field(default="developer", min_length=1, max_length=40)
    problem_slug: str = Field(..., min_length=1, max_length=128)
    language: LanguageType
    code: str = Field(..., max_length=100000)


class TestCaseResultOut(BaseModel):
    index: int
    status: str
    passed: bool
    is_sample: bool
    input_data: str
    expected_output: str
    actual_output: str
    stderr: str
    execution_time_ms: float
    memory_kb: float


class JudgeResponseOut(BaseModel):
    submission_uid: Optional[str] = None
    mode: Literal["samples", "custom", "submit"]
    problem_slug: str
    language: LanguageType
    verdict: str
    compile_output: str = ""
    passed_count: int
    total_count: int
    max_runtime_ms: float
    avg_runtime_ms: float
    max_memory_kb: float
    test_results: List[TestCaseResultOut]


class UserCreateRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=40)
    display_name: Optional[str] = Field(default=None, max_length=100)


class UserOut(BaseModel):
    username: str
    display_name: str
