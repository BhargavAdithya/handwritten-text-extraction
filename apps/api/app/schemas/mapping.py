from enum import Enum
from pydantic import BaseModel, Field


class MappingStatus(str, Enum):
    MATCHED = "matched"
    UNANSWERED = "unanswered"
    UNMATCHED = "unmatched"


class GradeVerdict(str, Enum):
    CORRECT = "correct"
    PARTIALLY_CORRECT = "partially_correct"
    INCORRECT = "incorrect"
    NOT_GRADED = "not_graded"


class Mapping(BaseModel):
    question_id: str
    answer_id: str | None = Field(default=None, description="Null when status is 'unanswered'")
    confidence: float = Field(..., ge=0, le=1)
    status: MappingStatus
    method: str = Field(
        default="label_match",
        description="How the mapping was determined: 'label_match' or 'semantic_match'",
    )
    verdict: GradeVerdict = GradeVerdict.NOT_GRADED
    marks_awarded: float | None = None
    marks_total: float = 1.0
    feedback: str | None = None