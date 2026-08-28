"use client";

import { useRef, useState } from "react";
import { Upload, X, FileText } from "lucide-react";
import { cn } from "@/lib/utils";

interface FileDropzoneProps {
  label: string;
  highlight: string;
  file: File | null;
  onFileSelected: (file: File | null) => void;
  maxSizeMb?: number;
}

const ACCEPTED_TYPES = [".pdf", ".png", ".jpg", ".jpeg"];

export function FileDropzone({
  label,
  highlight,
  file,
  onFileSelected,
  maxSizeMb = 10,
}: FileDropzoneProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [localError, setLocalError] = useState<string | null>(null);

  function validateAndSet(candidate: File) {
    const ext = "." + candidate.name.split(".").pop()?.toLowerCase();
    if (!ACCEPTED_TYPES.includes(ext)) {
      setLocalError("Unsupported file type. Use PDF, PNG, or JPG.");
      return;
    }
    if (candidate.size > maxSizeMb * 1024 * 1024) {
      setLocalError(`File exceeds ${maxSizeMb}MB.`);
      return;
    }
    setLocalError(null);
    onFileSelected(candidate);
  }

  function handleDrop(e: React.DragEvent) {
    e.preventDefault();
    setIsDragging(false);
    const dropped = e.dataTransfer.files?.[0];
    if (dropped) validateAndSet(dropped);
  }

  function handleFileInput(e: React.ChangeEvent<HTMLInputElement>) {
    const selected = e.target.files?.[0];
    if (selected) validateAndSet(selected);
  }

  function formatSize(bytes: number): string {
    return `${(bytes / (1024 * 1024)).toFixed(1)}MB`;
  }

  if (file) {
    return (
      <div className="rounded-2xl border border-neutral-200 bg-white p-4 flex items-center gap-3 relative">
        <div className="h-9 w-9 rounded-md bg-red-50 flex items-center justify-center shrink-0">
          <FileText size={18} className="text-red-500" />
        </div>
        <div className="min-w-0 flex-1">
          <p className="text-sm font-medium text-neutral-800 truncate">{file.name}</p>
          <p className="text-xs text-neutral-500">{formatSize(file.size)}</p>
        </div>
        <button
          onClick={() => onFileSelected(null)}
          className="h-6 w-6 rounded-full bg-neutral-800 text-white flex items-center justify-center hover:bg-neutral-700 shrink-0"
          aria-label={`Remove ${file.name}`}
        >
          <X size={14} />
        </button>
      </div>
    );
  }

  return (
    <div>
      <div
        onClick={() => inputRef.current?.click()}
        onDragOver={(e) => {
          e.preventDefault();
          setIsDragging(true);
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
        className={cn(
          "rounded-2xl border-2 border-dashed bg-white p-8 flex flex-col items-center justify-center gap-3 cursor-pointer transition-colors text-center",
          isDragging ? "border-orange-400 bg-orange-50" : "border-neutral-200 hover:border-neutral-300"
        )}
      >
        <div className="h-10 w-10 rounded-lg bg-neutral-100 flex items-center justify-center">
          <Upload size={18} className="text-neutral-600" />
        </div>
        <p className="text-sm font-semibold text-neutral-900">
          Upload <span className="text-orange-500">{highlight}</span>
        </p>
        <p className="text-xs text-neutral-400">Max {maxSizeMb}MB</p>
        <input
          ref={inputRef}
          type="file"
          accept={ACCEPTED_TYPES.join(",")}
          onChange={handleFileInput}
          className="hidden"
        />
      </div>
      {localError && <p className="text-xs text-red-500 mt-2">{localError}</p>}
    </div>
  );
}