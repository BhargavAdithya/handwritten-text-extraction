"use client";

import { useRouter } from "next/navigation";
import { Sparkles, AlertCircle } from "lucide-react";
import { useJobPolling } from "@/hooks/usePolling";
import { Button } from "@/components/ui/Button";
import { useEffect } from "react";

const STAGE_LABELS: Record<string, string> = {
  uploading: "Uploading files...",
  reading_question_paper: "Extracting questions...",
  reading_answer_sheet: "Reading handwritten answers...",
  mapping_answers: "Mapping answers to questions...",
  grading: "Analyzing assessment...",
  complete: "Complete",
  failed: "Something went wrong",
};

interface ProcessingScreenProps {
  jobId: string;
}

export function ProcessingScreen({ jobId }: ProcessingScreenProps) {
  const router = useRouter();
  const { job, error } = useJobPolling(jobId);

  useEffect(() => {
    if (job?.stage === "complete" && job.assessment_id) {
      router.push(`/assessment?id=${job.assessment_id}`);
    }
  }, [job, router]);

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center gap-4 text-center px-6 animate-in fade-in slide-in-from-bottom-2 duration-300">
        <div className="h-14 w-14 rounded-full bg-red-50 flex items-center justify-center">
          <AlertCircle size={26} className="text-red-500" />
        </div>
        <div>
          <p className="font-semibold text-neutral-900">Processing failed</p>
          <p className="text-sm text-neutral-500 mt-1 max-w-sm">{error}</p>
        </div>
        <Button variant="secondary" onClick={() => router.push("/")}>
          Try again
        </Button>
      </div>
    );
  }

  const stageLabel = job ? STAGE_LABELS[job.stage] ?? "Processing..." : "Starting...";

  return (
    <div className="flex flex-col items-center justify-center gap-3 text-center">
      <Sparkles size={40} className="text-orange-500 animate-pulse" />
      <p className="text-lg font-semibold text-neutral-900">{stageLabel}</p>
      <p className="text-sm text-neutral-400">This may take a while</p>
    </div>
  );
}