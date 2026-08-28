"use client";

import { Home, School, ClipboardList, FileClock, Library, Settings } from "lucide-react";
import { cn } from "@/lib/utils";

const navItems = [
  { label: "Home", icon: Home },
  { label: "My Classroom", icon: School },
  { label: "Assignments", icon: ClipboardList },
  { label: "Exams", icon: FileClock, active: true },
  { label: "My Library", icon: Library },
];

export function Sidebar() {
  return (
    <aside className="hidden md:flex md:w-64 flex-col bg-neutral-950 text-white p-4 h-screen sticky top-0">
      <div className="flex items-center gap-2 px-2 py-2 mb-4">
        <div className="h-7 w-7 rounded bg-white flex items-center justify-center text-neutral-950 font-bold text-sm">
          V
        </div>
        <span className="font-semibold text-lg">VedaAI</span>
      </div>

      <button className="flex items-center gap-2 rounded-full bg-neutral-800 hover:bg-neutral-700 px-4 py-2.5 text-sm font-medium mb-6 transition-colors">
        <span className="text-orange-400">✦</span>
        AI Teacher&apos;s Toolkit
      </button>

      <nav className="flex-1 space-y-1">
        {navItems.map(({ label, icon: Icon, active }) => (
          <div
            key={label}
            className={cn(
              "flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm cursor-pointer transition-colors",
              active
                ? "bg-neutral-800 text-white font-medium"
                : "text-neutral-400 hover:bg-neutral-900 hover:text-neutral-200"
            )}
          >
            <Icon size={18} />
            {label}
          </div>
        ))}
      </nav>

      <div className="mt-auto pt-4 border-t border-neutral-800">
        <div className="flex items-center gap-2 px-2">
          <Settings size={16} className="text-neutral-400" />
          <span className="text-sm text-neutral-400">Settings</span>
        </div>
        <div className="mt-3 flex items-center gap-2 rounded-lg bg-neutral-900 p-2.5">
          <div className="h-8 w-8 rounded-full bg-neutral-700 flex items-center justify-center text-xs">
            🏫
          </div>
          <div className="text-xs">
            <p className="font-medium text-neutral-200">Delhi Public School</p>
            <p className="text-neutral-500">Bokaro Steel City</p>
          </div>
        </div>
      </div>
    </aside>
  );
}