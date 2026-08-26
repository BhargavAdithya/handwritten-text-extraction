import json
import re

from app.core.exceptions import AIProcessingError


def parse_json_response(raw_text: str) -> dict:
    """
    Gemini sometimes wraps JSON in markdown code fences or adds stray text.
    This strips that and parses safely, raising a clear error if it still fails.
    """
    cleaned = raw_text.strip()

    # Strip markdown code fences if present
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    cleaned = cleaned.strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Last resort: try to find the first { ... } block
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass
        raise AIProcessingError(f"Could not parse AI response as JSON: {raw_text[:200]}")