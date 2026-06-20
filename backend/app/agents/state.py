"""LangGraph workflow state."""

from typing import Any, TypedDict


class CompanyAnalysisState(TypedDict, total=False):
    analysis_id: str
    company_url: str
    company_name: str | None
    domain: str | None
    purpose: str
    depth: str

    crawled_pages: list[dict[str, Any]]
    discovered_sources: list[dict[str, Any]]
    all_sources: list[dict[str, Any]]

    company_profile: dict[str, Any] | None
    financials: dict[str, Any] | None
    stakeholders: list[dict[str, Any]]
    clients_partners: list[dict[str, Any]]
    competitors: list[dict[str, Any]]
    news: list[dict[str, Any]]
    risks: list[dict[str, Any]]

    source_confidence: list[dict[str, Any]]
    final_report: dict[str, Any] | None

    warnings: list[str]
    errors: list[str]
    current_step: str
    status: str
    progress: int
