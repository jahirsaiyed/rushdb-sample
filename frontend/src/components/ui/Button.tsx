import { type ButtonHTMLAttributes } from "react";

type ButtonVariant = "primary" | "secondary" | "ghost" | "destructive";
type ButtonSize = "sm" | "md" | "lg";

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
}

const variantClasses: Record<ButtonVariant, string> = {
  primary: "bg-navy text-surface hover:bg-navy-hover",
  secondary: "bg-transparent text-navy border border-navy hover:bg-navy-light",
  ghost: "bg-transparent text-slate-light hover:bg-border-light",
  destructive: "bg-error text-surface hover:bg-error-text",
};

const sizeClasses: Record<ButtonSize, string> = {
  sm: "px-[14px] py-[6px] text-sm h-8",
  md: "px-[22px] py-[10px] text-sm h-[42px]",
  lg: "px-7 py-3 text-base h-12",
};

export function Button({
  variant = "primary",
  size = "md",
  className = "",
  disabled,
  children,
  ...props
}: ButtonProps) {
  return (
    <button
      className={`inline-flex items-center justify-center font-medium rounded-DEFAULT transition-colors cursor-pointer
        ${variantClasses[variant]} ${sizeClasses[size]}
        ${disabled ? "opacity-40 cursor-not-allowed pointer-events-none" : ""}
        ${className}`}
      disabled={disabled}
      {...props}
    >
      {children}
    </button>
  );
}
