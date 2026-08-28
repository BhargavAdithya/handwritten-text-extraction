"use client";

import { useEffect, useState } from "react";
import { getAssessment, ApiError } from "@/lib/api";
import { Assessment } from "@/types/assessment";

export function useAssessment(assessmentId: string | null) {
  const [assessment, setAssessment] = useState<Assessment | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!assessmentId) {
      setIsLoading(false);
      return;
    }

    let cancelled = false;

    async function load() {
      try {
        const result = await getAssessment(assessmentId as string);
        if (!cancelled) setAssessment(result);
      } catch (err) {
        if (!cancelled) {
          setError(err instanceof ApiError ? err.message : "Could not load assessment.");
        }
      } finally {
        if (!cancelled) setIsLoading(false);
      }
    }

    load();
    return () => {
      cancelled = true;
    };
  }, [assessmentId]);

  return { assessment, isLoading, error };
}