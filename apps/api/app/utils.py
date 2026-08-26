import re
import uuid


def new_id(prefix: str = "") -> str:
    suffix = uuid.uuid4().hex[:12]
    return f"{prefix}_{suffix}" if prefix else suffix


def normalize_question_label(raw: str) -> tuple[str, str, str | None]:
    """
    Normalizes a question label into (id, number, subpart).
    Handles: '11(a)', '11 (a)', '11. a', '11(a).', '11a', '11'
    Returns e.g. ('11a', '11', 'a') or ('11', '11', None)
    """
    cleaned = raw.strip().rstrip(".").strip()
    # Match patterns like "11(a)", "11 (a)", "11.a", "11 a", "11a"
    match = re.match(r"^(\d+)\s*[\.\(]?\s*([a-zA-Z]?)\)?\.?$", cleaned)
    if not match:
        # Fallback: strip everything non-alphanumeric, best effort
        fallback = re.sub(r"[^a-zA-Z0-9]", "", cleaned).lower()
        return fallback, fallback, None

    number, subpart = match.group(1), match.group(2).lower()
    if subpart:
        return f"{number}{subpart}", number, subpart
    return number, number, None


def display_label(number: str, subpart: str | None) -> str:
    return f"{number}({subpart})" if subpart else number


def validate_file_extension(filename: str, allowed: tuple[str, ...] = (".pdf", ".png", ".jpg", ".jpeg")) -> bool:
    lower = filename.lower()
    return any(lower.endswith(ext) for ext in allowed)