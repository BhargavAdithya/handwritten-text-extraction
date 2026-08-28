"use client";

import { useEffect, useRef, useState, useCallback } from "react";
import { getJobStatus, ApiError } from "@/lib/api";
import { ProcessingJob } from "@/types/assessment";

const POLL_INTERVAL_MS = 2000;

export function useJobPolling(jobId: string | null) {
  const [job, setJob] = useState<ProcessingJob | null>(null);
  const [error, setError] = useState<string | null>(null);
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null);

  const clearPolling = useCallback(() => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
      intervalRef.current = null;
    }
  }, []);

  useEffect(() => {
    if (!jobId) return;

    let cancelled = false;

    async function poll() {
      try {
        const result = await getJobStatus(jobId as string);
        if (cancelled) return;

        setJob(result);

        if (result.stage === "complete" || result.stage === "failed") {
          clearPolling();
          if (result.stage === "failed") {
            setError(result.error || "Processing failed.");
          }
        }
      } catch (err) {
        if (cancelled) return;
        clearPolling();
        setError(err instanceof ApiError ? err.message : "Could not check processing status.");
      }
    }

    poll(); // fire immediately, then on interval
    intervalRef.current = setInterval(poll, POLL_INTERVAL_MS);

    return () => {
      cancelled = true;
      clearPolling();
    };
  }, [jobId, clearPolling]);

  return { job, error };
}