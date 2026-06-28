interface ChipProps {
  variant?: "filter" | "filter-active" | "success" | "warning" | "error";
  children: React.ReactNode;
  onClick?: () => void;
}

const variantClasses: Record<string, string> = {
  filter: "bg-bg text-navy border border-border",
  "filter-active": "bg-navy text-surface",
  success: "bg-success-bg text-success-text",
  warning: "bg-warning-bg text-warning-text",
  error: "bg-error-bg text-error-text",
};

export function Chip({ variant = "filter", children, onClick }: ChipProps) {
  const Tag = onClick ? "button" : "span";
  return (
    <Tag
      className={`inline-flex items-center px-3 py-1 rounded-sm text-xs font-medium uppercase tracking-[0.5px]
        ${variantClasses[variant]}
        ${onClick ? "cursor-pointer" : ""}`}
      onClick={onClick}
    >
      {children}
    </Tag>
  );
}
