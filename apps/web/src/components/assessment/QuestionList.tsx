"use client";

import { useState } from "react";
import { QuestionCard } from "./QuestionCard";
import { Assessment } from "@/types/assessment";

interface QuestionListProps {
  assessment: Assessment;
  activeQuestionId: string | null;
  onSelectQuestion: (questionId: string) => void;
}

export function QuestionList({ assessment, activeQuestionId, onSelectQuestion }: QuestionListProps) {
  const [expandedId, setExpandedId] = useState<string | null>(null);

  const mappingByQuestionId = new Map(assessment.mappings.map((m) => [m.question_id, m]));
  const answerById = new Map(assessment.answers.map((a) => [a.id, a]));

  function handleSelect(questionId: string) {
    onSelectQuestion(questionId);
    setExpandedId((prev) => (prev === questionId ? null : questionId));
  }

  return (
    <div className="flex flex-col h-full">
      <div className="flex items-center justify-between px-4 py-3 border-b border-neutral-100">
        <h2 className="text-sm font-semibold text-neutral-700">
          Extracted Questions (from question paper)
        </h2>
      </div>
      <div className="flex-1 overflow-y-auto px-2 py-2 space-y-1">
        {assessment.questions.map((question, index) => {
          const mapping = mappingByQuestionId.get(question.id);
          const answer = mapping?.answer_id ? answerById.get(mapping.answer_id) : undefined;

          return (
            <QuestionCard
              key={question.id}
              question={question}
              mapping={mapping}
              answer={answer}
              index={index}
              isActive={activeQuestionId === question.id}
              isExpanded={expandedId === question.id}
              onSelect={() => handleSelect(question.id)}
            />
          );
        })}

        {assessment.unmatched_answers.length > 0 && (
          <div className="mt-4 px-1">
            <p className="text-xs font-semibold text-amber-600 mb-2 px-2">
              Unmatched Answers ({assessment.unmatched_answers.length})
            </p>
            {assessment.unmatched_answers.map((answer) => (
              <div
                key={answer.id}
                className="rounded-xl border border-amber-200 bg-amber-50 px-3 py-2 mb-1"
              >
                <p className="text-xs text-neutral-700 line-clamp-2">{answer.text}</p>
                <p className="text-[10px] text-amber-600 mt-1">
                  {answer.detected_label
                    ? `Detected label: ${answer.detected_label}`
                    : "No label detected"}{" "}
                  · confidence {formatConfidenceInline(answer.confidence)}
                </p>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

function formatConfidenceInline(confidence: number): string {
  return `${Math.round(confidence * 100)}%`;
}