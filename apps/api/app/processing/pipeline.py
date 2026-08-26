from app.schemas.processing import ProcessingStage
from app.services.document_service import file_to_page_images
from app.services.question_extractor import extract_questions
from app.services.answer_extractor import extract_answers
from app.services.answer_mapper import map_answers_to_questions
from app.services.assessment_service import build_assessment
from app.storage.memory_store import store


def run_pipeline(
    job_id: str,
    question_paper_bytes: bytes,
    question_paper_filename: str,
    answer_sheet_bytes: bytes,
    answer_sheet_filename: str,
) -> None:
    """
    Runs the full extraction pipeline synchronously, updating job status in the
    store as it progresses. Called from a background task by the upload route.
    """
    try:
        store.update_job(job_id, stage=ProcessingStage.READING_QUESTION_PAPER,
                          progress_percent=15, message="Reading question paper...")
        qp_pages = file_to_page_images(question_paper_bytes, question_paper_filename)
        questions = extract_questions(qp_pages)

        store.update_job(job_id, stage=ProcessingStage.READING_ANSWER_SHEET,
                          progress_percent=45, message="Reading handwritten answers...")
        as_pages = file_to_page_images(answer_sheet_bytes, answer_sheet_filename)
        answers = extract_answers(as_pages)

        # Save page images so the frontend can render the answer sheet viewer
        for i, page_bytes in enumerate(as_pages, start=1):
            store.save_page_image(job_id, i, page_bytes)

        store.update_job(job_id, stage=ProcessingStage.MAPPING_ANSWERS,
                          progress_percent=75, message="Mapping answers to questions...")
        mappings, unmatched_answers = map_answers_to_questions(questions, answers)

        assessment = build_assessment(
            questions=questions,
            answers=answers,
            mappings=mappings,
            unmatched_answers=unmatched_answers,
            total_pages=len(as_pages),
        )

        # Re-key page images under the real assessment id (was stored under job_id)
        for i, page_bytes in enumerate(as_pages, start=1):
            store.save_page_image(assessment.id, i, page_bytes)

        store.save_assessment(assessment.id, assessment.model_dump(mode="json"))

        store.update_job(
            job_id,
            stage=ProcessingStage.COMPLETE,
            progress_percent=100,
            message="Complete",
            assessment_id=assessment.id,
        )

    except Exception as e:
        store.update_job(
            job_id,
            stage=ProcessingStage.FAILED,
            progress_percent=0,
            message="Processing failed.",
            error=str(e),
        )