import { ProcessingJob, Assessment } from "@/types/assessment";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

class ApiError extends Error {
  constructor(message: string, public status: number) {
    super(message);
    this.name = "ApiError";
  }
}

async function handleResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let detail = `Request failed with status ${res.status}`;
    try {
      const body = await res.json();
      detail = body.detail || detail;
    } catch {
      // response wasn't JSON, keep default message
    }
    throw new ApiError(detail, res.status);
  }
  return res.json() as Promise<T>;
}

export async function uploadFiles(
  questionPaper: File,
  answerSheet: File
): Promise<ProcessingJob> {
  const formData = new FormData();
  formData.append("question_paper", questionPaper);
  formData.append("answer_sheet", answerSheet);

  const res = await fetch(`${API_BASE_URL}/api/v1/upload`, {
    method: "POST",
    body: formData,
  });

  return handleResponse<ProcessingJob>(res);
}

export async function getJobStatus(jobId: string): Promise<ProcessingJob> {
  const res = await fetch(`${API_BASE_URL}/api/v1/process/${jobId}`);
  return handleResponse<ProcessingJob>(res);
}

export async function getAssessment(assessmentId: string): Promise<Assessment> {
  const res = await fetch(`${API_BASE_URL}/api/v1/assessment/${assessmentId}`);
  return handleResponse<Assessment>(res);
}

export function getAssessmentPageImageUrl(assessmentId: string, page: number): string {
  return `${API_BASE_URL}/api/v1/assessment/${assessmentId}/pages/${page}`;
}

export { ApiError };