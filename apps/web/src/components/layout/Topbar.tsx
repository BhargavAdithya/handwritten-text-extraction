"use client";

import { ArrowLeft, Bell, Sparkles, HelpCircle, Menu } from "lucide-react";

interface TopbarProps {
  breadcrumb?: string;
  onMenuClick?: () => void;
}

export function Topbar({ breadcrumb = "Exams", onMenuClick }: TopbarProps) {
  return (
    <header className="flex items-center justify-between border-b border-neutral-200 bg-white px-4 md:px-6 py-3">
      <div className="flex items-center gap-3 text-neutral-600 text-sm">
        <button onClick={onMenuClick} className="md:hidden">
          <Menu size={20} />
        </button>
        <ArrowLeft size={18} className="hidden md:block cursor-pointer" />
        <span className="hidden md:inline">{breadcrumb}</span>
      </div>

      <div className="flex items-center gap-4">
        <HelpCircle size={18} className="hidden md:block text-neutral-500" />
        <div className="relative">
          <Bell size={18} className="text-neutral-500" />
          <span className="absolute -top-0.5 -right-0.5 h-2 w-2 rounded-full bg-red-500" />
        </div>
        <Sparkles size={18} className="text-neutral-500" />
        <div className="flex items-center gap-2">
          <div className="h-7 w-7 rounded-full bg-neutral-300 flex items-center justify-center text-xs font-medium">
            M
          </div>
          <span className="hidden md:inline text-sm font-medium text-neutral-800">
            Madhur Rastogi
          </span>
        </div>
      </div>
    </header>
  );
}