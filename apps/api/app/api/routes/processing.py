from fastapi import APIRouter

from app.core.exceptions import JobNotFoundError
from app.schemas.processing import ProcessingJob
from app.storage.memory_store import store

router = APIRouter(prefix="/api/v1", tags=["processing"])


@router.get("/process/{job_id}", response_model=ProcessingJob)
def get_job_status(job_id: str):
    job = store.get_job(job_id)
    if not job:
        raise JobNotFoundError(job_id)
    return job