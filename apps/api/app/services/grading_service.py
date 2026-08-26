"""
Optional grading — implemented only after extraction/mapping/highlighting
are solid, per assignment priority order. Stubbed for now so imports don't break.
"""
from app.schemas.question import Question
from app.schemas.answer import Answer
from app.schemas.mapping import Mapping


def grade_assessment(
    questions: list[Question], answers: list[Answer], mappings: list[Mapping]
) -> dict | None:
    """Returns None for now — grading is a stretch goal, wired in later if time permits."""
    return None