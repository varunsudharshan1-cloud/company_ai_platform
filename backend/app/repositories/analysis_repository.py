"""Analysis repository."""

import json
import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db_models import Analysis, ChatMessage, Report, Source
from app.models.schemas import WORKFLOW_STEPS


class AnalysisRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_analysis(
        self,
        company_url: str,
        purpose: str,
        depth: str,
    ) -> Analysis:
        analysis = Analysis(
            id=str(uuid.uuid4()),
            company_url=company_url,
            purpose=purpose,
            depth=depth,
            status="started",
            current_step=WORKFLOW_STEPS[0],
            progress=0,
        )
        self.session.add(analysis)
        await self.session.commit()
        await self.session.refresh(analysis)
        return analysis

    async def get_analysis(self, analysis_id: str) -> Analysis | None:
        result = await self.session.execute(select(Analysis).where(Analysis.id == analysis_id))
        return result.scalar_one_or_none()

    async def update_progress(
        self,
        analysis_id: str,
        *,
        status: str | None = None,
        current_step: str | None = None,
        progress: int | None = None,
        company_name: str | None = None,
        domain: str | None = None,
        error_message: str | None = None,
        warnings: list[str] | None = None,
    ) -> None:
        analysis = await self.get_analysis(analysis_id)
        if not analysis:
            return
        if status is not None:
            analysis.status = status
        if current_step is not None:
            analysis.current_step = current_step
        if progress is not None:
            analysis.progress = progress
        if company_name is not None:
            analysis.company_name = company_name
        if domain is not None:
            analysis.domain = domain
        if error_message is not None:
            analysis.error_message = error_message
        if warnings is not None:
            analysis.warnings_json = json.dumps(warnings)
        analysis.updated_at = datetime.now(timezone.utc)
        await self.session.commit()

    async def add_source(
        self,
        analysis_id: str,
        *,
        url: str,
        title: str | None,
        source_type: str | None,
        content: str | None,
        snippet: str | None = None,
        published_date: str | None = None,
        confidence: float | None = None,
    ) -> Source:
        source = Source(
            id=str(uuid.uuid4()),
            analysis_id=analysis_id,
            url=url,
            title=title,
            source_type=source_type,
            content=content,
            snippet=snippet,
            published_date=published_date,
            confidence=confidence,
        )
        self.session.add(source)
        await self.session.commit()
        return source

    async def list_sources(self, analysis_id: str) -> list[Source]:
        result = await self.session.execute(
            select(Source).where(Source.analysis_id == analysis_id)
        )
        return list(result.scalars().all())

    async def save_report(self, analysis_id: str, report_json: str) -> Report:
        report = Report(
            id=str(uuid.uuid4()),
            analysis_id=analysis_id,
            report_json=report_json,
        )
        self.session.add(report)
        await self.session.commit()
        return report

    async def get_latest_report(self, analysis_id: str) -> Report | None:
        result = await self.session.execute(
            select(Report)
            .where(Report.analysis_id == analysis_id)
            .order_by(Report.created_at.desc())
        )
        return result.scalars().first()

    async def add_chat_message(
        self,
        analysis_id: str,
        role: str,
        content: str,
        sources: list[str] | None = None,
    ) -> ChatMessage:
        message = ChatMessage(
            id=str(uuid.uuid4()),
            analysis_id=analysis_id,
            role=role,
            content=content,
            sources_json=json.dumps(sources or []),
        )
        self.session.add(message)
        await self.session.commit()
        return message

    async def list_chat_messages(self, analysis_id: str) -> list[ChatMessage]:
        result = await self.session.execute(
            select(ChatMessage)
            .where(ChatMessage.analysis_id == analysis_id)
            .order_by(ChatMessage.created_at.asc())
        )
        return list(result.scalars().all())

    def build_step_statuses(self, analysis: Analysis) -> list[dict[str, str]]:
        current = analysis.current_step
        current_index = WORKFLOW_STEPS.index(current) if current in WORKFLOW_STEPS else 0
        steps: list[dict[str, str]] = []
        for index, name in enumerate(WORKFLOW_STEPS[:-1]):
            if analysis.status == "failed" and index == current_index:
                status = "failed"
            elif index < current_index or analysis.status == "completed":
                status = "completed"
            elif index == current_index and analysis.status in {"running", "started"}:
                status = "running"
            else:
                status = "pending"
            steps.append({"name": name, "status": status})
        return steps
