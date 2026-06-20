"""Analysis orchestration service."""

import json
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.graph import run_analysis_workflow
from app.models.schemas import WORKFLOW_STEPS
from app.repositories.analysis_repository import AnalysisRepository
from app.utils.logging import get_logger

logger = get_logger(__name__)


class AnalysisService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = AnalysisRepository(session)

    async def start_analysis(self, company_url: str, purpose: str, depth: str) -> str:
        analysis = await self.repo.create_analysis(company_url, purpose, depth)
        return analysis.id

    async def run_workflow(self, analysis_id: str, company_url: str, purpose: str, depth: str) -> None:
        try:
            await self.repo.update_progress(
                analysis_id,
                status="running",
                current_step=WORKFLOW_STEPS[0],
                progress=5,
            )
            final_state = await run_analysis_workflow(
                analysis_id=analysis_id,
                company_url=company_url,
                purpose=purpose,
                depth=depth,
                progress_callback=self._make_progress_callback(analysis_id),
            )

            if final_state.get("status") == "failed":
                await self.repo.update_progress(
                    analysis_id,
                    status="failed",
                    error_message="; ".join(final_state.get("errors", ["Analysis failed"])),
                    warnings=final_state.get("warnings", []),
                )
                return

            report = final_state.get("final_report") or {}
            report_json = json.dumps(report, ensure_ascii=False)
            await self.repo.save_report(analysis_id, report_json)
            await self.repo.update_progress(
                analysis_id,
                status="completed",
                current_step="Completed",
                progress=100,
                company_name=final_state.get("company_name"),
                domain=final_state.get("domain"),
                warnings=final_state.get("warnings", []),
            )
        except Exception as exc:
            logger.exception("Workflow failed for analysis %s", analysis_id)
            await self.repo.update_progress(
                analysis_id,
                status="failed",
                error_message=str(exc),
            )

    def _make_progress_callback(self, analysis_id: str):
        async def callback(step: str, progress: int, **kwargs: Any) -> None:
            await self.repo.update_progress(
                analysis_id,
                status="running",
                current_step=step,
                progress=progress,
                company_name=kwargs.get("company_name"),
                domain=kwargs.get("domain"),
                warnings=kwargs.get("warnings"),
            )

        return callback

    async def get_status(self, analysis_id: str) -> dict[str, Any] | None:
        analysis = await self.repo.get_analysis(analysis_id)
        if not analysis:
            return None
        warnings = json.loads(analysis.warnings_json) if analysis.warnings_json else []
        return {
            "analysis_id": analysis.id,
            "status": analysis.status,
            "current_step": analysis.current_step,
            "progress": analysis.progress,
            "steps": self.repo.build_step_statuses(analysis),
            "warnings": warnings,
            "error_message": analysis.error_message,
        }

    async def get_report(self, analysis_id: str) -> dict[str, Any] | None:
        analysis = await self.repo.get_analysis(analysis_id)
        if not analysis:
            return None
        report = await self.repo.get_latest_report(analysis_id)
        if not report:
            return None
        return {
            "analysis_id": analysis.id,
            "company_name": analysis.company_name,
            "report": json.loads(report.report_json),
        }
