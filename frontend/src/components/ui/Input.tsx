import { type InputHTMLAttributes, useId } from "react";

interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  helperText?: string;
}

export function Input({
  label,
  error,
  helperText,
  className = "",
  disabled,
  ...props
}: InputProps) {
  const id = useId();

  return (
    <div className="flex flex-col gap-[6px]">
      {label && (
        <label
          htmlFor={id}
          className="text-sm font-medium text-navy"
        >
          {label}
        </label>
      )}
      <input
        id={id}
        className={`h-[42px] px-[14px] py-[10px] rounded-DEFAULT border text-sm font-body text-navy
          transition-all outline-none
          ${error
            ? "border-2 border-error shadow-[0_0_0_3px_var(--color-error-ring)]"
            : "border-border hover:border-navy focus:border-2 focus:border-navy focus:shadow-[0_0_0_3px_var(--color-focus-ring)]"
          }
          ${disabled ? "bg-disabled-bg border-border cursor-not-allowed" : "bg-surface"}
          ${className}`}
        disabled={disabled}
        aria-invalid={!!error}
        aria-describedby={error ? `${id}-error` : helperText ? `${id}-helper` : undefined}
        {...props}
      />
      {error && (
        <p id={`${id}-error`} className="text-xs text-error">
          {error}
        </p>
      )}
      {!error && helperText && (
        <p id={`${id}-helper`} className="text-xs text-slate">
          {helperText}
        </p>
      )}
    </div>
  );
}
