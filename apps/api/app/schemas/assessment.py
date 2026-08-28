from pydantic import BaseModel, Field

from app.schemas.question import Question
from app.schemas.answer import Answer
from app.schemas.mapping import Mapping


class AssessmentSummary(BaseModel):
    total_questions: int
    answered: int
    unanswered: int
    unmatched: int
    average_confidence: float | None = None
    total_marks_awarded: float | None = None
    total_marks_possible: float | None = None
    overall_feedback: str | None = None


class Assessment(BaseModel):
    id: str
    questions: list[Question] = Field(default_factory=list)
    answers: list[Answer] = Field(default_factory=list)
    mappings: list[Mapping] = Field(default_factory=list)
    unmatched_answers: list[Answer] = Field(
        default_factory=list, description="Answers that could not be confidently mapped"
    )
    total_pages: int = Field(default=0, description="Number of pages in the answer sheet")
    summary: AssessmentSummary