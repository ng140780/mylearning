import { useState } from "react";
import { Outlet } from "react-router-dom";
import { Sidebar } from "../components/Sidebar";
import { TopBar } from "../components/TopBar";

export function AppLayout() {
  const [isCollapsed, setIsCollapsed] = useState(false);
  const [isMobileOpen, setIsMobileOpen] = useState(false);

  return (
    <div className="flex min-h-screen bg-background text-on-surface">
      {isMobileOpen && (
        <button
          type="button"
          aria-label="Close navigation"
          className="fixed inset-0 z-40 bg-on-surface/40 lg:hidden"
          onClick={() => setIsMobileOpen(false)}
        />
      )}

      <Sidebar
        isCollapsed={isCollapsed}
        isMobileOpen={isMobileOpen}
        onCollapse={() => setIsCollapsed((value) => !value)}
        onNavigate={() => setIsMobileOpen(false)}
      />

      <div className="flex min-h-0 min-w-0 flex-1 flex-col">
        <TopBar
          isCollapsed={isCollapsed}
          onOpenMobile={() => setIsMobileOpen(true)}
        />
        <main className="mx-auto flex w-full max-w-[1200px] flex-1 flex-col px-4 py-6 lg:px-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
