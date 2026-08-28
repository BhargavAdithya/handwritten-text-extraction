"use client";

import { Suspense, useState } from "react";
import { useSearchParams } from "next/navigation";
import { Sidebar } from "@/components/layout/Sidebar";
import { Topbar } from "@/components/layout/Topbar";
import { SummaryBar } from "@/components/assessment/SummaryBar";
import { QuestionList } from "@/components/assessment/QuestionList";
import { AnswerViewer } from "@/components/assessment/AnswerViewer";
import { Spinner } from "@/components/ui/Spinner";
import { useAssessment } from "@/hooks/useAssessment";
import { AnswerRegion } from "@/types/answer";

function AssessmentContent() {
  const searchParams = useSearchParams();
  const assessmentId = searchParams.get("id");
  const { assessment, isLoading, error } = useAssessment(assessmentId);
  const [activeQuestionId, setActiveQuestionId] = useState<string | null>(null);
  const [mobileView, setMobileView] = useState<"questions" | "answer">("questions");

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-full">
        <Spinner size="lg" />
      </div>
    );
  }

  if (error || !assessment) {
    return (
      <div className="flex items-center justify-center h-full text-sm text-neutral-500">
        {error || "Assessment not found."}
      </div>
    );
  }

  const activeMapping = assessment.mappings.find((m) => m.question_id === activeQuestionId);
  const activeAnswer = activeMapping?.answer_id
    ? assessment.answers.find((a) => a.id === activeMapping.answer_id)
    : undefined;
  const activeRegions: AnswerRegion[] = activeAnswer?.regions ?? [];

  function handleSelectQuestion(questionId: string) {
    setActiveQuestionId(questionId);
    setMobileView("answer");
  }

  return (
    <div className="flex flex-col h-full">
      <SummaryBar summary={assessment.summary} />

      {/* Mobile tab switcher */}
      <div className="flex md:hidden border-b border-neutral-200 bg-white">
        <button
          onClick={() => setMobileView("questions")}
          className={`flex-1 py-2.5 text-sm font-medium ${
            mobileView === "questions"
              ? "text-neutral-900 border-b-2 border-orange-500"
              : "text-neutral-400"
          }`}
        >
          Questions
        </button>
        <button
          onClick={() => setMobileView("answer")}
          className={`flex-1 py-2.5 text-sm font-medium ${
            mobileView === "answer"
              ? "text-neutral-900 border-b-2 border-orange-500"
              : "text-neutral-400"
          }`}
        >
          Answer Sheet
        </button>
      </div>

      <div className="flex flex-1 min-h-0">
        <div
          className={`w-full md:w-[420px] shrink-0 border-r border-neutral-200 bg-white overflow-hidden ${
            mobileView === "questions" ? "block" : "hidden md:block"
          }`}
        >
          <QuestionList
            assessment={assessment}
            activeQuestionId={activeQuestionId}
            onSelectQuestion={handleSelectQuestion}
          />
        </div>

        <div className={`flex-1 min-w-0 ${mobileView === "answer" ? "block" : "hidden md:block"}`}>
          <AnswerViewer
            assessmentId={assessment.id}
            totalPages={assessment.total_pages}
            activeRegions={activeRegions}
          />
        </div>
      </div>
    </div>
  );
}

export default function AssessmentPage() {
  return (
    <div className="flex min-h-screen bg-neutral-100">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0 h-screen">
        <Topbar breadcrumb="Exams" />
        <main className="flex-1 min-h-0">
          <Suspense fallback={null}>
            <AssessmentContent />
          </Suspense>
        </main>
      </div>
    </div>
  );
}