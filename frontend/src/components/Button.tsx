import type { ButtonHTMLAttributes, ReactNode } from "react";

type ButtonVariant = "primary" | "secondary" | "text" | "danger";

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  children: ReactNode;
  variant?: ButtonVariant;
}

const variantClasses: Record<ButtonVariant, string> = {
  primary: "bg-primary-container text-on-primary-container hover:bg-primary",
  secondary:
    "border border-outline-variant bg-surface text-on-surface hover:bg-surface-container-low",
  text: "bg-transparent text-primary hover:bg-primary-tint",
  danger: "bg-error text-on-primary hover:bg-error/90",
};

export function Button({
  children,
  className = "",
  variant = "primary",
  type = "button",
  ...props
}: ButtonProps) {
  return (
    <button
      type={type}
      className={`inline-flex min-h-10 items-center justify-center gap-2 rounded px-4 py-2 text-label-lg transition-colors duration-120 ${variantClasses[variant]} ${className}`}
      {...props}
    >
      {children}
    </button>
  );
}
