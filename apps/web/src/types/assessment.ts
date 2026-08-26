import { Question } from "./question";
import { Answer } from "./answer";

export type MappingStatus = "matched" | "unanswered" | "unmatched";

export interface Mapping {
  question_id: string;
  answer_id: string | null;
  confidence: number;
  status: MappingStatus;
  method: string;
}

export interface AssessmentSummary {
  total_questions: number;
  answered: number;
  unanswered: number;
  unmatched: number;
  average_confidence: number | null;
}

export interface Assessment {
  id: string;
  questions: Question[];
  answers: Answer[];
  mappings: Mapping[];
  unmatched_answers: Answer[];
  total_pages: number;
  summary: AssessmentSummary;
}

export type ProcessingStage =
  | "uploading"
  | "reading_question_paper"
  | "reading_answer_sheet"
  | "mapping_answers"
  | "grading"
  | "complete"
  | "failed";

export interface ProcessingJob {
  job_id: string;
  stage: ProcessingStage;
  progress_percent: number;
  message: string;
  assessment_id: string | null;
  error: string | null;
}