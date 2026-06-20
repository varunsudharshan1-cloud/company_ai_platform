"""LangGraph company analysis workflow."""

import json
from collections.abc import Awaitable, Callable
from typing import Any

from langchain_core.runnables import RunnableConfig
from langgraph.graph import END, StateGraph

from app.agents.prompts import (
    CLIENT_PARTNER_PROMPT,
    COMPANY_PROFILE_PROMPT,
    COMPETITOR_PROMPT,
    FINANCIAL_PROMPT,
    REPORT_PROMPT,
    RISK_NEWS_PROMPT,
    STAKEHOLDER_PROMPT,
)
from app.agents.state import CompanyAnalysisState
from app.config import get_settings
from app.database import AsyncSessionLocal
from app.models.schemas import WORKFLOW_STEPS
from app.repositories.analysis_repository import AnalysisRepository
from app.services.crawler_service import CrawlerService
from app.services.embedding_service import EmbeddingService
from app.services.llm_service import LLMService, LLMServiceError
from app.services.qdrant_service import QdrantService
from app.services.search_service import SearchService
from app.storage.local_storage import LocalStorage
from app.utils.confidence import source_priority
from app.utils.logging import get_logger
from app.utils.text_cleaning import guess_company_name_from_title
from app.utils.url_utils import extract_domain, normalize_url

logger = get_logger(__name__)
settings = get_settings()

ProgressCallback = Callable[..., Awaitable[None]]


async def run_analysis_workflow(
    analysis_id: str,
    company_url: str,
    purpose: str,
    depth: str,
    progress_callback: ProgressCallback | None = None,
) -> CompanyAnalysisState:
    graph = build_graph()
    initial_state: CompanyAnalysisState = {
        "analysis_id": analysis_id,
        "company_url": company_url,
        "purpose": purpose,
        "depth": depth,
        "crawled_pages": [],
        "discovered_sources": [],
        "all_sources": [],
        "stakeholders": [],
        "clients_partners": [],
        "competitors": [],
        "news": [],
        "risks": [],
        "source_confidence": [],
        "warnings": [],
        "errors": [],
        "current_step": WORKFLOW_STEPS[0],
        "status": "running",
        "progress": 0,
    }
    config = {"configurable": {"progress_callback": progress_callback}}
    result = await graph.ainvoke(initial_state, config=config)
    return result


def build_graph():
    workflow = StateGraph(CompanyAnalysisState)
    workflow.add_node("url_intake", url_intake_node)
    workflow.add_node("website_crawler", website_crawler_node)
    workflow.add_node("search_discovery", search_discovery_node)
    workflow.add_node("company_profile", company_profile_node)
    workflow.add_node("financials", financials_node)
    workflow.add_node("stakeholders", stakeholders_node)
    workflow.add_node("clients_partners", clients_partners_node)
    workflow.add_node("competitors", competitors_node)
    workflow.add_node("risk_news", risk_news_node)
    workflow.add_node("source_verification", source_verification_node)
    workflow.add_node("report_generation", report_generation_node)

    workflow.set_entry_point("url_intake")
    workflow.add_edge("url_intake", "website_crawler")
    workflow.add_edge("website_crawler", "search_discovery")
    workflow.add_edge("search_discovery", "company_profile")
    workflow.add_edge("company_profile", "financials")
    workflow.add_edge("financials", "stakeholders")
    workflow.add_edge("stakeholders", "clients_partners")
    workflow.add_edge("clients_partners", "competitors")
    workflow.add_edge("competitors", "risk_news")
    workflow.add_edge("risk_news", "source_verification")
    workflow.add_edge("source_verification", "report_generation")
    workflow.add_edge("report_generation", END)
    return workflow.compile()


async def _update_progress(
    state: CompanyAnalysisState, config: RunnableConfig, step: str, progress: int
) -> None:
    callback: ProgressCallback | None = config.get("configurable", {}).get("progress_callback")
    state["current_step"] = step
    state["progress"] = progress
    if callback:
        await callback(
            step,
            progress,
            company_name=state.get("company_name"),
            domain=state.get("domain"),
            warnings=state.get("warnings", []),
        )


async def url_intake_node(state: CompanyAnalysisState, config: RunnableConfig) -> CompanyAnalysisState:
    await _update_progress(state, config, WORKFLOW_STEPS[0], 8)
    crawler = CrawlerService()
    try:
        normalized = normalize_url(state["company_url"])
        domain = extract_domain(normalized)
        reachable = await crawler.check_reachable(normalized)
        if not reachable:
            state["status"] = "failed"
            state["errors"].append("Website was unreachable. Please check the URL and try again.")
            return state

        html, title, _ = await crawler.fetch_page(normalized)
        company_name = guess_company_name_from_title(title, domain)
        state["company_url"] = normalized
        state["domain"] = domain
        state["company_name"] = company_name

        async with AsyncSessionLocal() as session:
            repo = AnalysisRepository(session)
            await repo.update_progress(
                state["analysis_id"],
                company_name=company_name,
                domain=domain,
            )
    except Exception as exc:
        state["status"] = "failed"
        state["errors"].append(str(exc))
    return state


async def website_crawler_node(state: CompanyAnalysisState, config: RunnableConfig) -> CompanyAnalysisState:
    if state.get("status") == "failed":
        return state
    await _update_progress(state, config, WORKFLOW_STEPS[1], 20)

    max_pages = (
        settings.max_crawl_pages_deep
        if state["depth"] == "Deep Research"
        else settings.max_crawl_pages_quick
    )
    crawler = CrawlerService()
    pages = await crawler.crawl_website(
        state["analysis_id"],
        state["company_url"],
        state["domain"] or "",
        max_pages=max_pages,
    )
    state["crawled_pages"] = pages
    state["all_sources"] = pages.copy()

    async with AsyncSessionLocal() as session:
        repo = AnalysisRepository(session)
        for page in pages:
            await repo.add_source(
                state["analysis_id"],
                url=page["url"],
                title=page.get("title"),
                source_type=page.get("source_type"),
                content=page.get("content"),
            )

    await _embed_sources(state, pages)
    if not pages:
        state["warnings"].append("No useful pages were found on the company website.")
    return state


async def search_discovery_node(state: CompanyAnalysisState, config: RunnableConfig) -> CompanyAnalysisState:
    if state.get("status") == "failed":
        return state
    await _update_progress(state, config, WORKFLOW_STEPS[2], 30)

    search = SearchService()
    company_name = state.get("company_name") or state.get("domain") or "company"
    results, warning = await search.search(company_name)
    if warning:
        state["warnings"].append(warning)

    state["discovered_sources"] = results
    state["all_sources"].extend(results)

    async with AsyncSessionLocal() as session:
        repo = AnalysisRepository(session)
        for item in results:
            await repo.add_source(
                state["analysis_id"],
                url=item.get("url", ""),
                title=item.get("title"),
                source_type=item.get("source_type"),
                content=item.get("snippet"),
                snippet=item.get("snippet"),
                published_date=item.get("published_date"),
            )
    return state


async def company_profile_node(state: CompanyAnalysisState, config: RunnableConfig) -> CompanyAnalysisState:
    if state.get("status") == "failed":
        return state
    await _update_progress(state, config, WORKFLOW_STEPS[3], 42)
    llm = LLMService()
    sources_text = llm.format_sources_for_prompt(state.get("all_sources", []))
    try:
        result = await llm.extract_json(COMPANY_PROFILE_PROMPT.format(sources=sources_text))
        state["company_profile"] = result
        if result.get("company_name"):
            state["company_name"] = result["company_name"]
    except LLMServiceError as exc:
        state["warnings"].append(str(exc))
        state["company_profile"] = _fallback_profile(state)
    return state


async def financials_node(state: CompanyAnalysisState, config: RunnableConfig) -> CompanyAnalysisState:
    if state.get("status") == "failed":
        return state
    await _update_progress(state, config, WORKFLOW_STEPS[4], 52)
    llm = LLMService()
    try:
        result = await llm.extract_json(
            FINANCIAL_PROMPT.format(sources=llm.format_sources_for_prompt(state.get("all_sources", [])))
        )
        state["financials"] = result
    except LLMServiceError as exc:
        state["warnings"].append(str(exc))
        state["financials"] = {
            "notes": "Financial details were not found in the collected public sources.",
            "overall_confidence": 0.0,
        }
    return state


async def stakeholders_node(state: CompanyAnalysisState, config: RunnableConfig) -> CompanyAnalysisState:
    if state.get("status") == "failed":
        return state
    await _update_progress(state, config, WORKFLOW_STEPS[5], 62)
    llm = LLMService()
    try:
        result = await llm.extract_json(
            STAKEHOLDER_PROMPT.format(sources=llm.format_sources_for_prompt(state.get("all_sources", [])))
        )
        state["stakeholders"] = result.get("stakeholders", [])
    except LLMServiceError as exc:
        state["warnings"].append(str(exc))
        state["stakeholders"] = []
    return state


async def clients_partners_node(state: CompanyAnalysisState, config: RunnableConfig) -> CompanyAnalysisState:
    if state.get("status") == "failed":
        return state
    await _update_progress(state, config, WORKFLOW_STEPS[6], 72)
    llm = LLMService()
    try:
        result = await llm.extract_json(
            CLIENT_PARTNER_PROMPT.format(
                sources=llm.format_sources_for_prompt(state.get("all_sources", []))
            )
        )
        state["clients_partners"] = result.get("clients_partners", [])
    except LLMServiceError as exc:
        state["warnings"].append(str(exc))
        state["clients_partners"] = []
    return state


async def competitors_node(state: CompanyAnalysisState, config: RunnableConfig) -> CompanyAnalysisState:
    if state.get("status") == "failed":
        return state
    await _update_progress(state, config, WORKFLOW_STEPS[7], 80)
    llm = LLMService()
    try:
        result = await llm.extract_json(
            COMPETITOR_PROMPT.format(
                company_profile=json.dumps(state.get("company_profile") or {}),
                sources=llm.format_sources_for_prompt(state.get("all_sources", [])),
            )
        )
        state["competitors"] = result.get("competitors", [])
    except LLMServiceError as exc:
        state["warnings"].append(str(exc))
        state["competitors"] = []
    return state


async def risk_news_node(state: CompanyAnalysisState, config: RunnableConfig) -> CompanyAnalysisState:
    if state.get("status") == "failed":
        return state
    await _update_progress(state, config, WORKFLOW_STEPS[8], 88)
    llm = LLMService()
    try:
        result = await llm.extract_json(
            RISK_NEWS_PROMPT.format(sources=llm.format_sources_for_prompt(state.get("all_sources", [])))
        )
        state["news"] = result.get("recent_news", [])
        state["risks"] = result.get("risks", [])
    except LLMServiceError as exc:
        state["warnings"].append(str(exc))
        state["news"] = []
        state["risks"] = [
            {
                "risk_type": "Analysis limited",
                "description": "Risk and news analysis requires OpenAI API key.",
                "severity": "low",
                "confidence": 0.0,
                "source": None,
            }
        ]
    return state


async def source_verification_node(state: CompanyAnalysisState, config: RunnableConfig) -> CompanyAnalysisState:
    if state.get("status") == "failed":
        return state
    await _update_progress(state, config, WORKFLOW_STEPS[9], 92)

    confidence_items: list[dict[str, Any]] = []
    for source in state.get("all_sources", []):
        base = 0.55 + (source_priority(source.get("source_type")) / 1000)
        confidence_items.append(
            {
                "url": source.get("url"),
                "title": source.get("title"),
                "source_type": source.get("source_type"),
                "confidence": round(min(base, 0.95), 2),
            }
        )
    state["source_confidence"] = confidence_items
    return state


async def report_generation_node(state: CompanyAnalysisState, config: RunnableConfig) -> CompanyAnalysisState:
    if state.get("status") == "failed":
        return state
    await _update_progress(state, config, WORKFLOW_STEPS[10], 96)

    extracted = {
        "company_name": state.get("company_name"),
        "company_url": state.get("company_url"),
        "company_profile": state.get("company_profile"),
        "financials": state.get("financials"),
        "stakeholders": state.get("stakeholders"),
        "clients_partners": state.get("clients_partners"),
        "competitors": state.get("competitors"),
        "recent_news": state.get("news"),
        "risks": state.get("risks"),
        "source_confidence": state.get("source_confidence"),
        "warnings": state.get("warnings"),
    }

    llm = LLMService()
    storage = LocalStorage()
    try:
        if llm.is_configured:
            report = await llm.extract_json(
                REPORT_PROMPT.format(extracted_data=json.dumps(extracted, ensure_ascii=False))
            )
        else:
            report = _fallback_report(state, extracted)
    except LLMServiceError:
        report = _fallback_report(state, extracted)

    report["sources"] = state.get("source_confidence", [])
    report["warnings"] = state.get("warnings", [])
    state["final_report"] = report
    storage.save_report_json(state["analysis_id"], json.dumps(report, ensure_ascii=False, indent=2))
    state["status"] = "completed"
    await _update_progress(state, config, "Completed", 100)
    return state


async def _embed_sources(state: CompanyAnalysisState, pages: list[dict]) -> None:
    embedding_service = EmbeddingService()
    qdrant = QdrantService()
    if not embedding_service.is_configured or not pages:
        return
    try:
        texts = [page.get("content", "")[:4000] for page in pages]
        vectors = await embedding_service.embed_texts(texts)
        documents = [
            {
                "analysis_id": state["analysis_id"],
                "company_name": state.get("company_name"),
                "source_url": page.get("url"),
                "source_type": page.get("source_type"),
                "title": page.get("title"),
                "content": page.get("content", "")[:4000],
            }
            for page in pages
        ]
        await qdrant.upsert_documents(state["analysis_id"], documents, vectors)
    except LLMServiceError as exc:
        state["warnings"].append(f"Embedding storage skipped: {exc}")


def _fallback_profile(state: CompanyAnalysisState) -> dict[str, Any]:
    return {
        "company_name": state.get("company_name"),
        "description": "Profile extraction requires OpenAI API key.",
        "overall_confidence": 0.0,
        "products_services": [],
        "target_customers": [],
    }


def _fallback_report(state: CompanyAnalysisState, extracted: dict[str, Any]) -> dict[str, Any]:
    profile = extracted.get("company_profile") or {}
    return {
        "executive_summary": (
            f"Basic intelligence gathered for {state.get('company_name') or state.get('domain')}. "
            "Add OPENAI_API_KEY for full AI-generated analysis."
        ),
        "key_highlights": [
            f"Crawled {len(state.get('crawled_pages', []))} pages from the official website.",
            f"Discovered {len(state.get('discovered_sources', []))} external sources.",
        ],
        "key_risks": ["Full risk analysis requires OpenAI API key."],
        "company_overview": profile,
        "products_services": profile.get("products_services", []),
        "financials": extracted.get("financials") or {},
        "stakeholders": extracted.get("stakeholders") or [],
        "clients_partners": extracted.get("clients_partners") or [],
        "competitors": extracted.get("competitors") or [],
        "recent_news": extracted.get("recent_news") or [],
        "risks": extracted.get("risks") or [],
        "source_confidence_summary": "Source confidence based on crawl and search results.",
        "recommended_next_questions": [
            "Who are the company's main competitors?",
            "Is this company financially stable?",
            "What are the major risk signals?",
        ],
    }
