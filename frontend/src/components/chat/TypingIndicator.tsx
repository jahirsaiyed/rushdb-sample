export function TypingIndicator({ agent }: { agent?: string }) {
  return (
    <div className="flex items-center gap-sm mb-md ml-10">
      <div className="flex gap-1 px-md py-sm bg-surface border border-border rounded-md">
        <span className="w-2 h-2 bg-slate rounded-full animate-bounce [animation-delay:0ms]" />
        <span className="w-2 h-2 bg-slate rounded-full animate-bounce [animation-delay:150ms]" />
        <span className="w-2 h-2 bg-slate rounded-full animate-bounce [animation-delay:300ms]" />
      </div>
      {agent && <span className="text-xs text-slate capitalize">{agent} is typing</span>}
    </div>
  );
}
