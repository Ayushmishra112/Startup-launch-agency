import re

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response
from pydantic import BaseModel, Field, field_validator

from app.api.dependencies import get_engagement_service
from app.application.engagement_service import EngagementService
from app.application.report_exporter import MarkdownReportExporter
from app.domain.engagement import EngagementSnapshot

router = APIRouter(prefix="/engagements", tags=["engagements"])


class CreateEngagementRequest(BaseModel):
    startup_idea: str = Field(min_length=10, max_length=5000)

    @field_validator("startup_idea")
    @classmethod
    def normalize_startup_idea(cls, value: str) -> str:
        normalized = value.strip()
        if len(normalized) < 10:
            raise ValueError("startup idea must contain at least 10 non-whitespace characters")
        return normalized


@router.post("", response_model=EngagementSnapshot, status_code=status.HTTP_202_ACCEPTED)
async def create_engagement(
    payload: CreateEngagementRequest,
    service: EngagementService = Depends(get_engagement_service),
) -> EngagementSnapshot:
    engagement = await service.create(payload.startup_idea)
    await service.start(engagement.id)
    return engagement


@router.get("/{engagement_id}", response_model=EngagementSnapshot)
async def get_engagement(
    engagement_id: str,
    service: EngagementService = Depends(get_engagement_service),
) -> EngagementSnapshot:
    engagement = await service.get(engagement_id)
    if engagement is None:
        raise HTTPException(status_code=404, detail="Engagement not found")
    return engagement


@router.post("/{engagement_id}/actions/cancel", response_model=EngagementSnapshot)
async def cancel_engagement(
    engagement_id: str,
    service: EngagementService = Depends(get_engagement_service),
) -> EngagementSnapshot:
    try:
        return await service.cancel(engagement_id)
    except KeyError as error:
        raise HTTPException(status_code=404, detail="Engagement not found") from error
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error


@router.post(
    "/{engagement_id}/actions/retry",
    response_model=EngagementSnapshot,
    status_code=status.HTTP_202_ACCEPTED,
)
async def retry_engagement(
    engagement_id: str,
    service: EngagementService = Depends(get_engagement_service),
) -> EngagementSnapshot:
    try:
        return await service.retry(engagement_id)
    except KeyError as error:
        raise HTTPException(status_code=404, detail="Engagement not found") from error
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error


@router.get("/{engagement_id}/report.md")
async def export_engagement_report(
    engagement_id: str,
    service: EngagementService = Depends(get_engagement_service),
) -> Response:
    engagement = await service.get(engagement_id)
    if engagement is None:
        raise HTTPException(status_code=404, detail="Engagement not found")
    safe_id = re.sub(r"[^a-zA-Z0-9_-]", "-", engagement.id)
    return Response(
        MarkdownReportExporter().export(engagement),
        media_type="text/markdown",
        headers={
            "Content-Disposition": 'attachment; filename="{}-report.md"'.format(
                safe_id
            )
        },
    )
