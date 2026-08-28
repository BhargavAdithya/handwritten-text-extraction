"use client";

import { useEffect, useRef, useState } from "react";
import { ChevronLeft, ChevronRight, Minus, Plus } from "lucide-react";
import { RegionHighlight } from "./RegionHighlight";
import { getAssessmentPageImageUrl } from "@/lib/api";
import { AnswerRegion } from "@/types/answer";

interface AnswerViewerProps {
  assessmentId: string;
  totalPages: number;
  activeRegions: AnswerRegion[];
}

export function AnswerViewer({ assessmentId, totalPages, activeRegions }: AnswerViewerProps) {
  const [currentPage, setCurrentPage] = useState(1);
  const [zoom, setZoom] = useState(100);
  const containerRef = useRef<HTMLDivElement>(null);

  // Jump to the first page that has an active region whenever selection changes
  useEffect(() => {
    if (activeRegions.length > 0) {
      setCurrentPage(activeRegions[0].page);
    }
  }, [activeRegions]);

  const regionsOnCurrentPage = activeRegions.filter((r) => r.page === currentPage);

  function goToPage(delta: number) {
    setCurrentPage((prev) => Math.min(Math.max(prev + delta, 1), totalPages));
  }

  return (
    <div className="flex flex-col h-full bg-neutral-900">
      <div className="flex items-center justify-between px-4 py-2.5 border-b border-neutral-800">
        <span className="text-sm font-medium text-neutral-200">Answer Sheet</span>
        <div className="flex items-center gap-3">
          <button
            onClick={() => setZoom((z) => Math.max(50, z - 10))}
            className="text-neutral-400 hover:text-white"
            aria-label="Zoom out"
          >
            <Minus size={16} />
          </button>
          <span className="text-xs text-neutral-400 w-10 text-center">{zoom}%</span>
          <button
            onClick={() => setZoom((z) => Math.min(200, z + 10))}
            className="text-neutral-400 hover:text-white"
            aria-label="Zoom in"
          >
            <Plus size={16} />
          </button>
          <div className="w-px h-4 bg-neutral-700 mx-1" />
          <button
            onClick={() => goToPage(-1)}
            disabled={currentPage <= 1}
            className="text-neutral-400 hover:text-white disabled:opacity-30"
            aria-label="Previous page"
          >
            <ChevronLeft size={16} />
          </button>
          <span className="text-xs text-neutral-300">
            Page {currentPage} of {totalPages}
          </span>
          <button
            onClick={() => goToPage(1)}
            disabled={currentPage >= totalPages}
            className="text-neutral-400 hover:text-white disabled:opacity-30"
            aria-label="Next page"
          >
            <ChevronRight size={16} />
          </button>
        </div>
      </div>

      <div ref={containerRef} className="flex-1 overflow-auto flex justify-center p-4">
        <div
          className="relative bg-white shadow-lg h-fit"
          style={{ width: `${zoom}%`, maxWidth: "900px" }}
        >
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            src={getAssessmentPageImageUrl(assessmentId, currentPage)}
            alt={`Answer sheet page ${currentPage}`}
            className="w-full h-auto block select-none"
            draggable={false}
          />
          {regionsOnCurrentPage.map((region, i) => (
            <RegionHighlight key={`${region.page}-${i}`} bbox={region.bbox} active />
          ))}
        </div>
      </div>

      {activeRegions.length > 1 && (
        <div className="px-4 py-2 border-t border-neutral-800 text-xs text-neutral-400">
          This answer spans pages {[...new Set(activeRegions.map((r) => r.page))].join(", ")}
        </div>
      )}
    </div>
  );
}