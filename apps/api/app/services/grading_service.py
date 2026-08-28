from app.ai.client import get_ai_client
from app.ai.prompts import GRADING_PROMPT
from app.ai.response_parser import parse_json_response
from app.schemas.question import Question
from app.schemas.answer import Answer
from app.schemas.mapping import Mapping, MappingStatus, GradeVerdict

VERDICT_MAP = {
    "correct": GradeVerdict.CORRECT,
    "partially_correct": GradeVerdict.PARTIALLY_CORRECT,
    "incorrect": GradeVerdict.INCORRECT,
}


def grade_assessment(
    questions: list[Question], answers: list[Answer], mappings: list[Mapping]
) -> list[Mapping]:
    """
    Grades every matched mapping in place (returns a new list; does not mutate input).
    Unanswered/unmatched mappings are left as NOT_GRADED with 0 marks awarded.
    """
    question_by_id = {q.id: q for q in questions}
    answer_by_id = {a.id: a for a in answers}
    graded: list[Mapping] = []

    for mapping in mappings:
        if mapping.status != MappingStatus.MATCHED or not mapping.answer_id:
            # Unanswered questions get 0 marks out of the default total, no AI call needed
            updated = mapping.model_copy(update={
                "verdict": GradeVerdict.NOT_GRADED,
                "marks_awarded": 0.0,
                "marks_total": 1.0,
            })
            graded.append(updated)
            continue

        question = question_by_id.get(mapping.question_id)
        answer = answer_by_id.get(mapping.answer_id)

        if not question or not answer or not answer.text.strip():
            graded.append(mapping.model_copy(update={
                "verdict": GradeVerdict.NOT_GRADED,
                "marks_awarded": 0.0,
                "marks_total": 1.0,
            }))
            continue

        result = _grade_single_answer(question.text, answer.text)

        if result is None:
            # Grading failed (AI error) — leave ungraded rather than guessing
            graded.append(mapping.model_copy(update={
                "verdict": GradeVerdict.NOT_GRADED,
                "marks_awarded": None,
                "marks_total": 1.0,
            }))
            continue

        graded.append(mapping.model_copy(update={
            "verdict": VERDICT_MAP.get(result["verdict"], GradeVerdict.NOT_GRADED),
            "marks_awarded": float(result["marks_awarded"]),
            "marks_total": float(result.get("marks_total", 1.0)),
            "feedback": result.get("feedback"),
        }))

    return graded


def _grade_single_answer(question_text: str, answer_text: str) -> dict | None:
    prompt = GRADING_PROMPT.format(
        question_text=question_text[:1000],
        answer_text=answer_text[:2000],
    )
    try:
        client = get_ai_client()
        raw_text = client.generate_from_text(prompt)
        parsed = parse_json_response(raw_text)
    except Exception:
        return None

    if "verdict" not in parsed or "marks_awarded" not in parsed:
        return None

    return parsed