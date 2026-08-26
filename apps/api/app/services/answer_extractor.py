from app.ai.client import get_ai_client
from app.ai.prompts import ANSWER_EXTRACTION_PROMPT
from app.ai.response_parser import parse_json_response
from app.schemas.answer import Answer, AnswerRegion, BBox
from app.utils import new_id


def _bbox_1000_to_fraction(bbox_1000: list[float]) -> BBox:
    """Converts Gemini's [y_min, x_min, y_max, x_max] on a 0-1000 grid
    into our documented {x, y, width, height} as 0-1 fractions."""
    y_min, x_min, y_max, x_max = bbox_1000
    return BBox(
        x=max(0.0, x_min / 1000),
        y=max(0.0, y_min / 1000),
        width=max(0.0, (x_max - x_min) / 1000),
        height=max(0.0, (y_max - y_min) / 1000),
    )


def extract_answers(page_images: list[bytes]) -> list[Answer]:
    """
    Extracts answer blocks per page, then stitches together blocks that are
    marked as continuations (multi-page answers) into single logical Answers.
    """
    total_pages = len(page_images)
    raw_blocks: list[dict] = []

    for page_num, image_bytes in enumerate(page_images, start=1):
        prompt = ANSWER_EXTRACTION_PROMPT.format(page_number=page_num, total_pages=total_pages)
        client = get_ai_client()
        raw_text = client.generate_from_image(prompt, image_bytes)
        parsed = parse_json_response(raw_text)

        for block in parsed.get("answer_blocks", []):
            bbox_1000 = block.get("bbox_1000")
            if not bbox_1000 or len(bbox_1000) != 4:
                continue

            raw_blocks.append({
                "detected_label": block.get("detected_label"),
                "text": block.get("text", "").strip(),
                "bbox": _bbox_1000_to_fraction(bbox_1000),
                "page": page_num,
                "continues_from_previous_page": block.get("continues_from_previous_page", False),
                "cut_off_at_bottom": block.get("cut_off_at_bottom", False),
                "confidence": block.get("confidence", 0.5),
            })

    return _stitch_multi_page_answers(raw_blocks)


def _stitch_multi_page_answers(blocks: list[dict]) -> list[Answer]:
    """
    Merges consecutive blocks across pages when a block is marked as
    continuing from the previous page and the prior page's last block
    was cut off at the bottom — treats them as ONE logical answer with
    multiple regions, per the multi-page answer requirement.
    """
    answers: list[Answer] = []
    pending_continuation: Answer | None = None

    for block in blocks:
        is_continuation = block["continues_from_previous_page"] and pending_continuation is not None

        if is_continuation:
            pending_continuation.text += "\n" + block["text"]
            pending_continuation.regions.append(
                AnswerRegion(page=block["page"], bbox=block["bbox"])
            )
            pending_continuation.confidence = min(pending_continuation.confidence, block["confidence"])
        else:
            answer = Answer(
                id=new_id("answer"),
                detected_label=block["detected_label"],
                text=block["text"],
                regions=[AnswerRegion(page=block["page"], bbox=block["bbox"])],
                confidence=block["confidence"],
            )
            answers.append(answer)
            pending_continuation = answer if block["cut_off_at_bottom"] else None
            if not block["cut_off_at_bottom"]:
                pending_continuation = None
                continue

        if not block["cut_off_at_bottom"]:
            pending_continuation = None

    return answers