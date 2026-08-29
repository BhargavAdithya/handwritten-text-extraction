"""
Thin abstraction over the AI provider so the model can be swapped later
without touching services/ or prompts.py call sites.
"""
import time
from google import genai
from google.genai import types

from app.core.config import get_settings
from app.core.exceptions import AIProcessingError

settings = get_settings()

MAX_RETRIES = 3
RETRY_BACKOFF_SECONDS = [2, 5, 10]


class AIClient:
    def __init__(self) -> None:
        if not settings.gemini_api_key:
            raise AIProcessingError("GEMINI_API_KEY is not configured.")
        self._client = genai.Client(api_key=settings.gemini_api_key)
        self._model = "gemini-3.6-flash"

    def _call_with_retry(self, contents: list) -> str:
        last_error: Exception | None = None

        for attempt in range(MAX_RETRIES):
            try:
                response = self._client.models.generate_content(
                    model=self._model,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.1,
                    ),
                )
                return response.text
            except Exception as e:
                last_error = e
                is_retryable = "503" in str(e) or "UNAVAILABLE" in str(e) or "overloaded" in str(e).lower()

                if is_retryable and attempt < MAX_RETRIES - 1:
                    time.sleep(RETRY_BACKOFF_SECONDS[attempt])
                    continue
                break

        raise AIProcessingError(f"AI request failed after {MAX_RETRIES} attempts: {last_error}")

    def generate_from_image(self, prompt: str, image_bytes: bytes, mime_type: str = "image/png") -> str:
        contents = [
            types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
            prompt,
        ]
        return self._call_with_retry(contents)

    def generate_from_text(self, prompt: str) -> str:
        return self._call_with_retry([prompt])


_client_instance: AIClient | None = None


def get_ai_client() -> AIClient:
    global _client_instance
    if _client_instance is None:
        _client_instance = AIClient()
    return _client_instance