import { Avatar } from "../ui";

interface MessageBubbleProps {
  content: string;
  role: "user" | "assistant";
  agent?: string;
  timestamp?: string;
  error?: boolean;
  onRetry?: () => void;
}

export function MessageBubble({ content, role, agent, timestamp, error, onRetry }: MessageBubbleProps) {
  const isUser = role === "user";

  return (
    <div className={`flex gap-sm ${isUser ? "flex-row-reverse" : "flex-row"} mb-md`}>
      {!isUser && <Avatar name={agent ?? "Agent"} size={32} />}
      <div className={`max-w-[70%] flex flex-col ${isUser ? "items-end" : "items-start"}`}>
        {!isUser && agent && (
          <span className="text-xs text-slate mb-1 capitalize">{agent} agent</span>
        )}
        <div
          className={`px-md py-sm rounded-md text-sm whitespace-pre-wrap break-words
            ${isUser ? "bg-teal text-surface" : "bg-surface border border-border text-navy"}
            ${error ? "border-error" : ""}`}
        >
          {content}
        </div>
        <div className="flex items-center gap-xs mt-1">
          {timestamp && <span className="text-xs text-slate">{timestamp}</span>}
          {error && onRetry && (
            <button
              onClick={onRetry}
              className="text-xs text-error hover:text-error-text cursor-pointer"
            >
              Retry
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
