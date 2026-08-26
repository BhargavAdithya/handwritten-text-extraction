from fastapi import APIRouter, UploadFile, File, BackgroundTasks

from app.core.config import get_settings
from app.core.exceptions import InvalidFileError, FileTooLargeError
from app.schemas.processing import ProcessingJob, ProcessingStage
from app.storage.memory_store import store
from app.processing.pipeline import run_pipeline
from app.utils import new_id, validate_file_extension

router = APIRouter(prefix="/api/v1", tags=["upload"])
settings = get_settings()


async def _read_and_validate(file: UploadFile) -> bytes:
    if not validate_file_extension(file.filename or ""):
        raise InvalidFileError(f"Unsupported file type: {file.filename}. Use PDF, PNG, or JPG.")

    content = await file.read()
    if len(content) > settings.max_upload_size_bytes:
        raise FileTooLargeError(
            f"'{file.filename}' exceeds the {settings.max_upload_size_mb}MB limit."
        )
    if len(content) == 0:
        raise InvalidFileError(f"'{file.filename}' is empty.")

    return content


@router.post("/upload", response_model=ProcessingJob)
async def upload_files(
    background_tasks: BackgroundTasks,
    question_paper: UploadFile = File(...),
    answer_sheet: UploadFile = File(...),
):
    qp_bytes = await _read_and_validate(question_paper)
    as_bytes = await _read_and_validate(answer_sheet)

    job_id = new_id("job")
    job = ProcessingJob(
        job_id=job_id,
        stage=ProcessingStage.UPLOADING,
        progress_percent=5,
        message="Files uploaded, starting processing...",
    )
    store.create_job(job_id, job.model_dump(mode="json"))

    background_tasks.add_task(
        run_pipeline,
        job_id,
        qp_bytes,
        question_paper.filename or "question_paper.pdf",
        as_bytes,
        answer_sheet.filename or "answer_sheet.pdf",
    )

    return job