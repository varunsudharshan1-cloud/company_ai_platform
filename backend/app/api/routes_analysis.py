"""Analysis routes."""

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import AsyncSessionLocal, get_db
from app.models.schemas import (
    AnalysisStatusResponse,
    ReportResponse,
    StartAnalysisRequest,
    StartAnalysisResponse,
    WorkflowStep,
)
from app.services.analysis_service import AnalysisService
from app.utils.url_utils import normalize_url

router = APIRouter(prefix="/api/analysis", tags=["analysis"])


async def _run_background_workflow(analysis_id: str, company_url: str, purpose: str, depth: str) -> None:
    async with AsyncSessionLocal() as session:
        service = AnalysisService(session)
        await service.run_workflow(analysis_id, company_url, purpose, depth)


@router.post("/start", response_model=StartAnalysisResponse)
async def start_analysis(
    payload: StartAnalysisRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
) -> StartAnalysisResponse:
    try:
        normalized_url = normalize_url(payload.company_url)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    service = AnalysisService(db)
    analysis_id = await service.start_analysis(normalized_url, payload.purpose, payload.depth)
    background_tasks.add_task(
        _run_background_workflow,
        analysis_id,
        normalized_url,
        payload.purpose,
        payload.depth,
    )
    return StartAnalysisResponse(analysis_id=analysis_id, status="started")


@router.get("/{analysis_id}/status", response_model=AnalysisStatusResponse)
async def get_analysis_status(
    analysis_id: str,
    db: AsyncSession = Depends(get_db),
) -> AnalysisStatusResponse:
    service = AnalysisService(db)
    status = await service.get_status(analysis_id)
    if not status:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return AnalysisStatusResponse(
        analysis_id=status["analysis_id"],
        status=status["status"],
        current_step=status["current_step"],
        progress=status["progress"],
        steps=[WorkflowStep(**step) for step in status["steps"]],
        warnings=status.get("warnings", []),
        error_message=status.get("error_message"),
    )


@router.get("/{analysis_id}/report", response_model=ReportResponse)
async def get_report(
    analysis_id: str,
    db: AsyncSession = Depends(get_db),
) -> ReportResponse:
    service = AnalysisService(db)
    report = await service.get_report(analysis_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found or analysis still running")
    return ReportResponse(**report)
