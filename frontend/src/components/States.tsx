import type { ReactNode } from "react";

export function EmptyState({
  title,
  description,
  action,
}: {
  title: string;
  description: string;
  action?: ReactNode;
}) {
  return (
    <div className="flex flex-col items-center rounded-md border border-dashed border-outline-variant bg-surface px-6 py-10 text-center">
      <span
        className="material-symbols-outlined text-[32px] text-outline"
        aria-hidden="true"
      >
        inventory_2
      </span>
      <h2 className="mt-3 font-headline text-headline-sm">{title}</h2>
      <p className="mt-1 max-w-md text-body-md text-on-surface-variant">
        {description}
      </p>
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}

export function LoadingState({ label = "Loading" }: { label?: string }) {
  return (
    <div
      role="status"
      className="flex items-center gap-3 rounded-md border border-outline-variant bg-surface p-4 text-body-md"
    >
      <span className="size-5 animate-spin rounded-full border-2 border-primary-tint border-t-primary" />
      {label}
    </div>
  );
}
