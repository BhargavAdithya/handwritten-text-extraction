"use client";

import { FileDropzone } from "./FileDropzone";
import { Button } from "@/components/ui/Button";
import { Spinner } from "@/components/ui/Spinner";
import { useUpload } from "@/hooks/useUpload";

export function UploadCard() {
  const {
    questionPaper,
    answerSheet,
    setQuestionPaper,
    setAnswerSheet,
    canSubmit,
    isSubmitting,
    error,
    submit,
  } = useUpload();

  return (
    <div className="flex flex-col items-center text-center px-4 py-10 md:py-16">
      <h1 className="text-2xl md:text-3xl font-bold text-neutral-900">
        Upload{" "}
        <span className="bg-orange-100 text-orange-600 px-2 rounded">
          Question Paper &amp; Answer Sheets
        </span>
      </h1>
      <p className="text-neutral-500 mt-3 text-sm">Upload both files to get started</p>

      <div className="mt-8 h-20 w-20 rounded-full bg-orange-100 flex items-center justify-center text-3xl">
        👩‍🏫
      </div>

      <div className="mt-8 grid grid-cols-1 md:grid-cols-2 gap-4 w-full max-w-2xl">
        <FileDropzone
          label="question paper"
          highlight="Question Paper"
          file={questionPaper}
          onFileSelected={setQuestionPaper}
        />
        <FileDropzone
          label="answer sheet"
          highlight="Answer Sheet"
          file={answerSheet}
          onFileSelected={setAnswerSheet}
        />
      </div>

      {error && <p className="text-sm text-red-500 mt-4">{error}</p>}

      <Button onClick={submit} disabled={!canSubmit} className="mt-8 gap-2">
        {isSubmitting ? (
          <>
            <Spinner size="sm" className="border-white/30 border-t-white" />
            Starting...
          </>
        ) : (
          <>Start Mapping →</>
        )}
      </Button>

      <p className="text-xs text-neutral-400 mt-3">
        Once both files are uploaded, you&apos;ll be able to map answers with questions
      </p>
    </div>
  );
}