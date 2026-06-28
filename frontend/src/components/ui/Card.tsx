import { type HTMLAttributes } from "react";

interface CardProps extends HTMLAttributes<HTMLDivElement> {
  elevated?: boolean;
}

export function Card({ elevated, className = "", children, ...props }: CardProps) {
  return (
    <div
      className={`bg-surface rounded-DEFAULT p-lg
        ${elevated ? "shadow-md" : "border border-border"}
        ${className}`}
      {...props}
    >
      {children}
    </div>
  );
}
