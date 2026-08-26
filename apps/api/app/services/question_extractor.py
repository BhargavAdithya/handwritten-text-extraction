from app.ai.client import get_ai_client
from app.ai.prompts import QUESTION_EXTRACTION_PROMPT
from app.ai.response_parser import parse_json_response
from app.schemas.question import Question
from app.utils import normalize_question_label, display_label, new_id


def extract_questions(page_images: list[bytes]) -> list[Question]:
    """
    Runs question extraction per page, then merges into a single ordered list.
    Order is preserved strictly by page number then appearance order within page.
    """
    raw_entries: list[dict] = []
    total_pages = len(page_images)

    for page_num, image_bytes in enumerate(page_images, start=1):
        prompt = QUESTION_EXTRACTION_PROMPT.format(page_number=page_num, total_pages=total_pages)
        client = get_ai_client()
        raw_text = client.generate_from_image(prompt, image_bytes)
        parsed = parse_json_response(raw_text)

        for entry in parsed.get("questions", []):
            raw_entries.append({
                "raw_label": entry.get("raw_label", "").strip(),
                "text": entry.get("text", "").strip(),
                "page": page_num,
            })

    questions: list[Question] = []
    seen_ids: set[str] = set()

    for order, entry in enumerate(raw_entries, start=1):
        if not entry["raw_label"] or not entry["text"]:
            continue

        q_id, number, subpart = normalize_question_label(entry["raw_label"])

        # Guard against accidental duplicate extraction across overlapping page reads
        if q_id in seen_ids:
            continue
        seen_ids.add(q_id)

        questions.append(Question(
            id=q_id,
            number=number,
            subpart=subpart,
            display_label=display_label(number, subpart),
            text=entry["text"],
            order=order,
            page=entry["page"],
        ))

    return questions