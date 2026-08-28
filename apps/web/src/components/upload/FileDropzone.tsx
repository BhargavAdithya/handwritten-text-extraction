"use client";

import { useRef, useState, useEffect } from "react";
import { Upload, X, FileText, Check } from "lucide-react";
import { cn } from "@/lib/utils";

interface FileDropzoneProps {
  label: string;
  highlight: string;
  file: File | null;
  onFileSelected: (file: File | null) => void;
  maxSizeMb?: number;
}

const ACCEPTED_TYPES = [".pdf", ".png", ".jpg", ".jpeg"];
const SELECTION_LOADING_MS = 600;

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
  const [isConfirming, setIsConfirming] = useState(false);
  const [justConfirmed, setJustConfirmed] = useState(false);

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
    setIsConfirming(true);

    // Brief, real perceptual pause so the file "lands" deliberately rather than
    // snapping into place instantly — purely presentational, not simulating work.
    setTimeout(() => {
      setIsConfirming(false);
      setJustConfirmed(true);
      onFileSelected(candidate);
      setTimeout(() => setJustConfirmed(false), 1200);
    }, SELECTION_LOADING_MS);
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

  // --- Loading state (file picked, briefly confirming) ---
  if (isConfirming) {
    return (
      <div className="rounded-2xl border border-neutral-200 bg-white p-4 flex items-center gap-3">
        <div className="h-9 w-9 rounded-md bg-neutral-100 flex items-center justify-center shrink-0">
          <div className="h-4 w-4 rounded-full border-2 border-neutral-300 border-t-orange-500 animate-spin" />
        </div>
        <div className="min-w-0 flex-1">
          <p className="text-sm font-medium text-neutral-400 animate-pulse">Adding file...</p>
        </div>
      </div>
    );
  }

  // --- Filled state (file selected) ---
  if (file) {
    return (
      <div
        className={cn(
          "rounded-2xl border bg-white p-4 flex items-center gap-3 relative transition-all duration-300",
          justConfirmed ? "border-green-300 shadow-md" : "border-neutral-200 hover:border-neutral-300 hover:shadow-sm"
        )}
      >
        <div
          className={cn(
            "h-9 w-9 rounded-md flex items-center justify-center shrink-0 transition-colors duration-300",
            justConfirmed ? "bg-green-50" : "bg-red-50"
          )}
        >
          {justConfirmed ? (
            <Check size={16} className="text-green-500" />
          ) : (
            <FileText size={18} className="text-red-500" />
          )}
        </div>
        <div className="min-w-0 flex-1">
          <p className="text-sm font-medium text-neutral-800 truncate">{file.name}</p>
          <p className="text-xs text-neutral-500">{formatSize(file.size)}</p>
        </div>
        <button
          onClick={() => onFileSelected(null)}
          className="h-6 w-6 rounded-full bg-neutral-800 text-white flex items-center justify-center hover:bg-neutral-700 active:scale-90 transition-all shrink-0"
          aria-label={`Remove ${file.name}`}
        >
          <X size={14} />
        </button>
      </div>
    );
  }

  // --- Empty state (dropzone) ---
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
          "group rounded-2xl border-2 border-dashed bg-white p-8 flex flex-col items-center justify-center gap-3 cursor-pointer text-center",
          "transition-all duration-200 ease-out",
          "hover:border-orange-300 hover:shadow-md hover:-translate-y-0.5",
          "active:scale-[0.98] active:shadow-sm",
          isDragging ? "border-orange-400 bg-orange-50 shadow-md scale-[1.01]" : "border-neutral-200"
        )}
      >
        <div
          className={cn(
            "h-10 w-10 rounded-lg bg-neutral-100 flex items-center justify-center transition-all duration-200",
            "group-hover:bg-orange-50 group-hover:scale-110",
            isDragging && "bg-orange-100 scale-110"
          )}
        >
          <Upload
            size={18}
            className={cn(
              "text-neutral-600 transition-colors duration-200",
              "group-hover:text-orange-500",
              isDragging && "text-orange-500"
            )}
          />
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
      {localError && <p className="text-xs text-red-500 mt-2 animate-in fade-in">{localError}</p>}
    </div>
  );
}