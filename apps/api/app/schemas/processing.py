from enum import Enum
from pydantic import BaseModel, Field


class ProcessingStage(str, Enum):
    UPLOADING = "uploading"
    READING_QUESTION_PAPER = "reading_question_paper"
    READING_ANSWER_SHEET = "reading_answer_sheet"
    MAPPING_ANSWERS = "mapping_answers"
    GRADING = "grading"
    COMPLETE = "complete"
    FAILED = "failed"


class ProcessingJob(BaseModel):
    job_id: str
    stage: ProcessingStage = ProcessingStage.UPLOADING
    progress_percent: int = Field(default=0, ge=0, le=100)
    message: str = ""
    assessment_id: str | None = None
    error: str | None = None