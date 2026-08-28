import { AssessmentSummary } from "@/types/assessment";

interface SummaryBarProps {
  summary: AssessmentSummary;
}

export function SummaryBar({ summary }: SummaryBarProps) {
  const stats = [
    { label: "Questions", value: summary.total_questions },
    { label: "Answered", value: summary.answered, className: "text-green-600" },
    { label: "Unanswered", value: summary.unanswered, className: "text-neutral-500" },
    { label: "Unmatched", value: summary.unmatched, className: "text-amber-600" },
  ];

  const hasScore = summary.total_marks_awarded !== null && summary.total_marks_possible !== null;

  return (
    <div className="flex flex-wrap items-center gap-x-6 gap-y-2 border-b border-neutral-200 bg-white px-5 py-3">
      {stats.map((stat) => (
        <div key={stat.label} className="flex items-baseline gap-1.5">
          <span className={`text-lg font-bold ${stat.className ?? "text-neutral-900"}`}>
            {stat.value}
          </span>
          <span className="text-xs text-neutral-500">{stat.label}</span>
        </div>
      ))}

      {hasScore && (
        <div className="flex items-baseline gap-1.5">
          <span className="text-lg font-bold text-orange-600">
            {summary.total_marks_awarded}/{summary.total_marks_possible}
          </span>
          <span className="text-xs text-neutral-500">Score</span>
        </div>
      )}

      {summary.average_confidence !== null && (
        <div className="ml-auto text-xs text-neutral-400">
          Avg. confidence: {Math.round((summary.average_confidence ?? 0) * 100)}%
        </div>
      )}
    </div>
  );
}