from app.schemas.question import Question
from app.schemas.answer import Answer
from app.schemas.mapping import Mapping, MappingStatus
from app.schemas.assessment import Assessment, AssessmentSummary
from app.utils import new_id


def build_assessment(
    questions: list[Question],
    answers: list[Answer],
    mappings: list[Mapping],
    unmatched_answers: list[Answer],
    total_pages: int,
) -> Assessment:
    answered_count = sum(1 for m in mappings if m.status == MappingStatus.MATCHED)
    unanswered_count = sum(1 for m in mappings if m.status == MappingStatus.UNANSWERED)

    matched_confidences = [m.confidence for m in mappings if m.status == MappingStatus.MATCHED]
    avg_confidence = (
        round(sum(matched_confidences) / len(matched_confidences), 2)
        if matched_confidences else None
    )

    summary = AssessmentSummary(
        total_questions=len(questions),
        answered=answered_count,
        unanswered=unanswered_count,
        unmatched=len(unmatched_answers),
        average_confidence=avg_confidence,
    )

    return Assessment(
        id=new_id("assessment"),
        questions=sorted(questions, key=lambda q: q.order),
        answers=answers,
        mappings=mappings,
        unmatched_answers=unmatched_answers,
        total_pages=total_pages,
        summary=summary,
    )