import { useEffect } from "react";

interface ToastProps {
  message: string;
  type?: "error" | "success" | "info";
  onClose: () => void;
  duration?: number;
}

const typeClasses: Record<string, string> = {
  error: "bg-error text-surface",
  success: "bg-success text-surface",
  info: "bg-info text-surface",
};

export function Toast({ message, type = "error", onClose, duration = 5000 }: ToastProps) {
  useEffect(() => {
    const timer = setTimeout(onClose, duration);
    return () => clearTimeout(timer);
  }, [onClose, duration]);

  return (
    <div
      className={`fixed bottom-6 right-6 px-lg py-md rounded-DEFAULT shadow-lg z-50
        ${typeClasses[type]}`}
      role="alert"
    >
      <div className="flex items-center gap-sm">
        <span className="text-sm">{message}</span>
        <button onClick={onClose} className="ml-2 hover:opacity-70 cursor-pointer">
          ✕
        </button>
      </div>
    </div>
  );
}
