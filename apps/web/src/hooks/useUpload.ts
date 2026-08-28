"use client";

import { useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import { uploadFiles, ApiError } from "@/lib/api";

export function useUpload() {
  const router = useRouter();
  const [questionPaper, setQuestionPaper] = useState<File | null>(null);
  const [answerSheet, setAnswerSheet] = useState<File | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const canSubmit = !!questionPaper && !!answerSheet && !isSubmitting;

  const submit = useCallback(async () => {
    if (!questionPaper || !answerSheet) return;
    setIsSubmitting(true);
    setError(null);

    try {
      const job = await uploadFiles(questionPaper, answerSheet);
      router.push(`/processing?jobId=${job.job_id}`);
    } catch (err) {
      const message = err instanceof ApiError ? err.message : "Upload failed. Please try again.";
      setError(message);
      setIsSubmitting(false);
    }
  }, [questionPaper, answerSheet, router]);

  return {
    questionPaper,
    answerSheet,
    setQuestionPaper,
    setAnswerSheet,
    canSubmit,
    isSubmitting,
    error,
    submit,
  };
}