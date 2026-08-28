import { Sidebar } from "@/components/layout/Sidebar";
import { Topbar } from "@/components/layout/Topbar";
import { UploadCard } from "@/components/upload/UploadCard";

export default function Home() {
  return (
    <div className="flex min-h-screen bg-neutral-100">
      <Sidebar />
      <div className="flex-1 flex flex-col min-w-0">
        <Topbar breadcrumb="Exams" />
        <main className="flex-1 flex items-center justify-center">
          <UploadCard />
        </main>
      </div>
    </div>
  );
}