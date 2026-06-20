"""Pydantic request/response schemas."""

from typing import Any, Literal

from pydantic import BaseModel, Field, HttpUrl


ResearchPurpose = Literal[
    "Sales Intelligence",
    "Investment Research",
    "Vendor Risk",
    "Market Research",
]
ResearchDepth = Literal["Quick Scan", "Deep Research"]
AnalysisStatus = Literal["pending", "started", "running", "completed", "failed"]
StepStatus = Literal["pending", "running", "completed", "failed"]


WORKFLOW_STEPS: list[str] = [
    "Validating URL",
    "Crawling company website",
    "Discovering external sources",
    "Extracting company profile",
    "Analyzing financials",
    "Mapping stakeholders",
    "Finding clients and partners",
    "Identifying competitors",
    "Checking news and risks",
    "Verifying sources",
    "Generating report",
    "Completed",
]


class HealthResponse(BaseModel):
    status: str = "ok"


class StartAnalysisRequest(BaseModel):
    company_url: str = Field(..., min_length=4, max_length=2048)
    purpose: ResearchPurpose = "Sales Intelligence"
    depth: ResearchDepth = "Quick Scan"


class StartAnalysisResponse(BaseModel):
    analysis_id: str
    status: str


class WorkflowStep(BaseModel):
    name: str
    status: StepStatus


class AnalysisStatusResponse(BaseModel):
    analysis_id: str
    status: AnalysisStatus
    current_step: str
    progress: int
    steps: list[WorkflowStep]
    warnings: list[str] = Field(default_factory=list)
    error_message: str | None = None


class ReportResponse(BaseModel):
    analysis_id: str
    company_name: str | None
    report: dict[str, Any]


class ChatRequest(BaseModel):
    analysis_id: str
    question: str = Field(..., min_length=1, max_length=4000)


class ChatResponse(BaseModel):
    answer: str
    sources: list[str] = Field(default_factory=list)


class ErrorResponse(BaseModel):
    detail: str
