"""
Thin abstraction over the AI provider so the model can be swapped later
without touching services/ or prompts.py call sites.
"""
from google import genai
from google.genai import types

from app.core.config import get_settings
from app.core.exceptions import AIProcessingError

settings = get_settings()


class AIClient:
    def __init__(self) -> None:
        if not settings.gemini_api_key:
            raise AIProcessingError("GEMINI_API_KEY is not configured.")
        self._client = genai.Client(api_key=settings.gemini_api_key)
        self._model = "gemini-2.0-flash"

    def generate_from_image(self, prompt: str, image_bytes: bytes, mime_type: str = "image/png") -> str:
        """Sends a single image + text prompt, returns raw text response."""
        try:
            response = self._client.models.generate_content(
                model=self._model,
                contents=[
                    types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                    prompt,
                ],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.1,
                ),
            )
            return response.text
        except Exception as e:
            raise AIProcessingError(f"AI request failed: {e}")

    def generate_from_text(self, prompt: str) -> str:
        """Text-only prompt (used for semantic matching fallback)."""
        try:
            response = self._client.models.generate_content(
                model=self._model,
                contents=[prompt],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.1,
                ),
            )
            return response.text
        except Exception as e:
            raise AIProcessingError(f"AI request failed: {e}")


# Singleton — created lazily on first use, not at import time, so app can
# start even before GEMINI_API_KEY is set (fails only when actually used).
_client_instance: AIClient | None = None


def get_ai_client() -> AIClient:
    global _client_instance
    if _client_instance is None:
        _client_instance = AIClient()
    return _client_instance