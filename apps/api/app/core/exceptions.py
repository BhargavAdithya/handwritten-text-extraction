from fastapi import HTTPException, status


class InvalidFileError(HTTPException):
    def __init__(self, detail: str):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


class FileTooLargeError(HTTPException):
    def __init__(self, detail: str = "File exceeds the maximum allowed size."):
        super().__init__(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail=detail)


class JobNotFoundError(HTTPException):
    def __init__(self, job_id: str):
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=f"Job '{job_id}' not found.")


class AssessmentNotFoundError(HTTPException):
    def __init__(self, assessment_id: str):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Assessment '{assessment_id}' not found.",
        )


class AIProcessingError(HTTPException):
    def __init__(self, detail: str = "AI processing failed. Please try again."):
        super().__init__(status_code=status.HTTP_502_BAD_GATEWAY, detail=detail)