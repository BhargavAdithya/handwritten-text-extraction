from app.ai.client import get_ai_client
from app.ai.prompts import SEMANTIC_MATCH_PROMPT
from app.ai.response_parser import parse_json_response
from app.schemas.question import Question
from app.schemas.answer import Answer
from app.schemas.mapping import Mapping, MappingStatus
from app.utils import normalize_question_label

LABEL_MATCH_MIN_CONFIDENCE = 0.55


def map_answers_to_questions(
    questions: list[Question], answers: list[Answer]
) -> tuple[list[Mapping], list[Answer]]:
    """
    Two-pass mapping:
      Pass 1: direct label-based matching (high confidence)
      Pass 2: semantic fallback via AI for answers with no confident label match
    Returns (mappings, unmatched_answers)
    """
    question_by_id = {q.id: q for q in questions}
    mappings: list[Mapping] = []
    matched_answer_ids: set[str] = set()
    matched_question_ids: set[str] = set()

    # --- Pass 1: label-based matching ---
    for answer in answers:
        if not answer.detected_label:
            continue

        q_id, _, _ = normalize_question_label(answer.detected_label)

        if q_id in question_by_id and q_id not in matched_question_ids:
            if answer.confidence >= LABEL_MATCH_MIN_CONFIDENCE:
                mappings.append(Mapping(
                    question_id=q_id,
                    answer_id=answer.id,
                    confidence=answer.confidence,
                    status=MappingStatus.MATCHED,
                    method="label_match",
                ))
                matched_answer_ids.add(answer.id)
                matched_question_ids.add(q_id)

    # --- Pass 2: semantic fallback for remaining unlabeled/low-confidence answers ---
    unanswered_questions = [q for q in questions if q.id not in matched_question_ids]
    unmatched_candidates = [a for a in answers if a.id not in matched_answer_ids]

    unmatched_answers: list[Answer] = []

    for answer in unmatched_candidates:
        if not unanswered_questions:
            unmatched_answers.append(answer)
            continue

        best_match = _semantic_match(answer, unanswered_questions)

        if best_match and best_match["question_id"] in question_by_id:
            q_id = best_match["question_id"]
            mappings.append(Mapping(
                question_id=q_id,
                answer_id=answer.id,
                confidence=best_match["confidence"],
                status=MappingStatus.MATCHED,
                method="semantic_match",
            ))
            matched_question_ids.add(q_id)
            unanswered_questions = [q for q in unanswered_questions if q.id != q_id]
        else:
            unmatched_answers.append(answer)

    # --- Mark remaining questions as unanswered ---
    for question in questions:
        if question.id not in matched_question_ids:
            mappings.append(Mapping(
                question_id=question.id,
                answer_id=None,
                confidence=0.0,
                status=MappingStatus.UNANSWERED,
                method="none",
            ))

    return mappings, unmatched_answers


def _semantic_match(answer: Answer, candidates: list[Question]) -> dict | None:
    if not answer.text.strip():
        return None

    question_list_str = "\n".join(f"- {q.id}: {q.text}" for q in candidates)
    prompt = SEMANTIC_MATCH_PROMPT.format(
        unanswered_questions=question_list_str,
        answer_text=answer.text[:1000],
    )

    try:
        client = get_ai_client()
        raw_text = client.generate_from_text(prompt)
        parsed = parse_json_response(raw_text)
    except Exception:
        return None

    question_id = parsed.get("best_match_question_id")
    confidence = parsed.get("confidence", 0.0)

    if not question_id or confidence < 0.4:
        return None

    return {"question_id": question_id, "confidence": confidence}