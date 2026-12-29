import type { ReactNode } from "react";

interface BadgeProps {
  children: ReactNode;
  tone?: "primary" | "success" | "warning" | "neutral";
}

const tones = {
  primary: "bg-primary-tint text-on-primary-tint",
  success: "bg-tertiary-container text-on-tertiary-container",
  warning: "bg-warning-container text-on-warning-container",
  neutral: "bg-surface-container text-on-surface-variant",
};

export function Badge({ children, tone = "neutral" }: BadgeProps) {
  return (
    <span
      className={`inline-flex items-center rounded-full px-2 py-1 text-label-sm ${tones[tone]}`}
    >
      {children}
    </span>
  );
}
