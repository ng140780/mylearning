import type { HTMLAttributes, ReactNode } from "react";

interface CardProps extends HTMLAttributes<HTMLDivElement> {
  children: ReactNode;
  interactive?: boolean;
}

export function Card({
  children,
  className = "",
  interactive = false,
  ...props
}: CardProps) {
  return (
    <div
      className={`rounded-md border border-outline-variant bg-surface ${interactive ? "transition-colors hover:border-primary" : ""} ${className}`}
      {...props}
    >
      {children}
    </div>
  );
}
