import { Outlet } from "react-router-dom";

export function AppLayout() {
  return (
    <div className="min-h-screen bg-background text-on-surface">
      <header className="h-16 border-b border-outline-variant bg-surface px-6">
        <div className="mx-auto flex h-full max-w-[1200px] items-center justify-between">
          <span className="font-headline text-headline-sm font-semibold">
            MyLearning
          </span>
          <span className="text-label-md text-on-surface-variant">
            Phase 1 foundation
          </span>
        </div>
      </header>
      <main className="mx-auto max-w-[1200px] px-4 py-8 sm:px-6">
        <Outlet />
      </main>
    </div>
  );
}
