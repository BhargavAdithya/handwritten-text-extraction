from pydantic import BaseModel, Field


class BBox(BaseModel):
    """Normalized bounding box. x, y, width, height are fractions (0-1) of the page's
    full width/height, so the frontend can scale to whatever render size it uses."""
    x: float = Field(..., ge=0, le=1)
    y: float = Field(..., ge=0, le=1)
    width: float = Field(..., ge=0, le=1)
    height: float = Field(..., ge=0, le=1)


class AnswerRegion(BaseModel):
    page: int = Field(..., description="1-indexed page number in the answer sheet")
    bbox: BBox


class Answer(BaseModel):
    id: str = Field(..., description="Internal answer id, e.g. 'answer_001'")
    detected_label: str | None = Field(
        default=None, description="Question label as written by student, if legible"
    )
    text: str = Field(..., description="Extracted handwritten text")
    regions: list[AnswerRegion] = Field(default_factory=list)
    confidence: float = Field(..., ge=0, le=1, description="Label/extraction confidence")