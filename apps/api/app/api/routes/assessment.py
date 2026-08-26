from fastapi import APIRouter, Response

from app.core.exceptions import AssessmentNotFoundError
from app.schemas.assessment import Assessment
from app.storage.memory_store import store

router = APIRouter(prefix="/api/v1", tags=["assessment"])


@router.get("/assessment/{assessment_id}", response_model=Assessment)
def get_assessment(assessment_id: str):
    assessment = store.get_assessment(assessment_id)
    if not assessment:
        raise AssessmentNotFoundError(assessment_id)
    return assessment


@router.get("/assessment/{assessment_id}/pages/{page}")
def get_assessment_page_image(assessment_id: str, page: int):
    image_bytes = store.get_page_image(assessment_id, page)
    if image_bytes is None:
        raise AssessmentNotFoundError(f"{assessment_id} (page {page})")
    return Response(content=image_bytes, media_type="image/png")