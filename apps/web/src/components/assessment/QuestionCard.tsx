"use client";

import { ChevronDown } from "lucide-react";
import { cn, formatConfidence } from "@/lib/utils";
import { Question } from "@/types/question";
import { Answer } from "@/types/answer";
import { Mapping } from "@/types/assessment";

interface QuestionCardProps {
  question: Question;
  mapping: Mapping | undefined;
  answer: Answer | undefined;
  index: number;
  isActive: boolean;
  isExpanded: boolean;
  onSelect: () => void;
}

const VERDICT_STYLES: Record<string, string> = {
  correct: "text-green-600",
  partially_correct: "text-amber-600",
  incorrect: "text-red-500",
  not_graded: "text-neutral-400",
};

export function QuestionCard({
  question,
  mapping,
  answer,
  isActive,
  isExpanded,
  onSelect,
}: QuestionCardProps) {
  const status = mapping?.status ?? "unanswered";
  const isGraded = mapping?.marks_awarded !== null && mapping?.marks_awarded !== undefined;

  const statusBadge = () => {
    if (status === "matched" && isGraded) {
      return (
        <span className={cn("text-xs font-semibold", VERDICT_STYLES[mapping!.verdict])}>
          {mapping!.marks_awarded}/{mapping!.marks_total}
        </span>
      );
    }
    if (status === "matched") {
      return (
        <span className="text-xs font-semibold text-green-600">
          {formatConfidence(mapping!.confidence)}
        </span>
      );
    }
    if (status === "unanswered") {
      return <span className="text-xs font-semibold text-neutral-400">—</span>;
    }
    return <span className="text-xs font-semibold text-amber-600">⚠</span>;
  };

  return (
    <div
      className={cn(
        "rounded-xl border transition-colors cursor-pointer",
        isActive ? "border-orange-300 bg-orange-50" : "border-transparent hover:bg-neutral-50"
      )}
      onClick={onSelect}
    >
      <div className="flex items-center gap-3 px-3 py-3">
        <div
          className={cn(
            "h-7 w-7 shrink-0 rounded-full flex items-center justify-center text-xs font-semibold",
            isActive ? "bg-orange-500 text-white" : "bg-neutral-100 text-neutral-600"
          )}
        >
          {question.display_label}
        </div>
        <p className="flex-1 text-sm text-neutral-800 leading-snug line-clamp-2">
          {question.text}
        </p>
        {statusBadge()}
        <ChevronDown
          size={16}
          className={cn(
            "text-neutral-400 shrink-0 transition-transform",
            isExpanded && "rotate-180"
          )}
        />
      </div>

      {isExpanded && (
        <div className="px-3 pb-3 space-y-2">
          {status === "unanswered" && (
            <p className="text-xs text-neutral-500 bg-neutral-100 rounded-lg px-3 py-2">
              No answer detected for this question.
            </p>
          )}
          {status === "matched" && answer && (
            <div className="text-xs text-neutral-600 bg-white border border-neutral-200 rounded-lg px-3 py-2">
              <p className="font-medium text-neutral-700 mb-1">Extracted Answer</p>
              <p className="leading-relaxed whitespace-pre-line">{answer.text}</p>
              <p className="mt-2 text-neutral-400">
                Mapping confidence: {formatConfidence(mapping!.confidence)}
                {mapping!.method === "semantic_match" && " · matched by content"}
              </p>
            </div>
          )}
          {status === "matched" && isGraded && mapping!.feedback && (
            <div className="text-xs bg-orange-50 border border-orange-100 rounded-lg px-3 py-2">
              <p className={cn("font-medium mb-1", VERDICT_STYLES[mapping!.verdict])}>
                AI Feedback
              </p>
              <p className="text-neutral-600">{mapping!.feedback}</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}