import { useState, useRef, type KeyboardEvent } from "react";
import { Button } from "../ui";

interface ChatInputProps {
  onSend: (message: string) => void;
  disabled?: boolean;
}

export function ChatInput({ onSend, disabled }: ChatInputProps) {
  const [value, setValue] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  function send() {
    const trimmed = value.trim();
    if (!trimmed) return;
    onSend(trimmed);
    setValue("");
    textareaRef.current?.focus();
  }

  function handleKeyDown(e: KeyboardEvent) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      send();
    }
  }

  return (
    <div className="flex gap-sm items-end p-md border-t border-border bg-surface">
      <textarea
        ref={textareaRef}
        value={value}
        onChange={(e) => setValue(e.target.value)}
        onKeyDown={handleKeyDown}
        placeholder="Type a message..."
        disabled={disabled}
        rows={1}
        className="flex-1 resize-none rounded-DEFAULT border border-border px-md py-sm text-sm
          focus:outline-none focus:border-navy focus:shadow-[0_0_0_3px_var(--color-focus-ring)]
          disabled:bg-disabled-bg"
      />
      <Button onClick={send} disabled={disabled || !value.trim()} size="md">
        Send
      </Button>
    </div>
  );
}
