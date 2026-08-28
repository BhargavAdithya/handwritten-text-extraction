"use client";

import { Suspense } from "react";
import { useSearchParams } from "next/navigation";
import { Sidebar } from "@/components/layout/Sidebar";
import { Topbar } from "@/components/layout/Topbar";
import { ProcessingScreen } from "@/components/processing/ProcessingScreen";

function ProcessingContent() {
  const searchParams = useSearchParams();
  const jobId = searchParams.get("jobId");

  if (!jobId) {
    return (
      <div className="flex items-center justify-center h-full text-neutral-500 text-sm">
        No job specified. Please upload your files first.
      </div>
    );
  }

  return <ProcessingScreen jobId={jobId} />;
}

export default function ProcessingPage() {
  return (
    <div className="flex min-h-screen bg-neutral-100">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Topbar breadcrumb="Exams" />
        <main className="flex-1 flex items-center justify-center">
          <Suspense fallback={null}>
            <ProcessingContent />
          </Suspense>
        </main>
      </div>
    </div>
  );
}