from enum import Enum
from pydantic import BaseModel, Field


class MappingStatus(str, Enum):
    MATCHED = "matched"
    UNANSWERED = "unanswered"
    UNMATCHED = "unmatched"


class Mapping(BaseModel):
    question_id: str
    answer_id: str | None = Field(default=None, description="Null when status is 'unanswered'")
    confidence: float = Field(..., ge=0, le=1)
    status: MappingStatus
    method: str = Field(
        default="label_match",
        description="How the mapping was determined: 'label_match' or 'semantic_match'",
    )