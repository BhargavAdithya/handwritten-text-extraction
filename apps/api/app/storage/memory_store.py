"""
Simple in-memory storage for jobs and assessments.
No database per assignment constraints — data lives only for the process lifetime.
"""
from typing import Any


class MemoryStore:
    def __init__(self) -> None:
        self._jobs: dict[str, dict[str, Any]] = {}
        self._assessments: dict[str, dict[str, Any]] = {}
        self._page_images: dict[str, dict[int, bytes]] = {}

    # --- Jobs (processing status) ---
    def create_job(self, job_id: str, data: dict[str, Any]) -> None:
        self._jobs[job_id] = data

    def get_job(self, job_id: str) -> dict[str, Any] | None:
        return self._jobs.get(job_id)

    def update_job(self, job_id: str, **fields: Any) -> None:
        if job_id in self._jobs:
            self._jobs[job_id].update(fields)

    # --- Assessments (final results) ---
    def save_assessment(self, assessment_id: str, data: dict[str, Any]) -> None:
        self._assessments[assessment_id] = data

    def get_assessment(self, assessment_id: str) -> dict[str, Any] | None:
        return self._assessments.get(assessment_id)

    # --- Page images (for rendering the answer sheet in the viewer) ---
    def save_page_image(self, assessment_id: str, page: int, image_bytes: bytes) -> None:
        self._page_images.setdefault(assessment_id, {})[page] = image_bytes

    def get_page_image(self, assessment_id: str, page: int) -> bytes | None:
        return self._page_images.get(assessment_id, {}).get(page)


# Singleton instance used across the app
store = MemoryStore()