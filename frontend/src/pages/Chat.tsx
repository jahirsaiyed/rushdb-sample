import { useEffect, useRef, useState } from "react";
import { useAuth } from "../hooks/useAuth";
import { useConversations } from "../hooks/useConversations";
import { useWebSocket } from "../hooks/useWebSocket";
import {
  MessageBubble,
  ChatInput,
  TypingIndicator,
  FeedbackCard,
  ConnectionBanner,
} from "../components/chat";
import { Spinner, Toast } from "../components/ui";

export default function Chat() {
  const { customerId } = useAuth();
  const { activeConvId, loading, error, startConversation, submitFeedback } = useConversations();
  const { messages, status, isTyping, typingAgent, sendMessage, setMessages } = useWebSocket(activeConvId);
  const [showFeedback, setShowFeedback] = useState(false);
  const [toast, setToast] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Auto-start conversation
  useEffect(() => {
    if (customerId && !activeConvId && !loading) {
      startConversation(customerId);
    }
  }, [customerId, activeConvId, loading, startConversation]);

  // Auto-scroll
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isTyping]);

  // Show error as toast
  useEffect(() => {
    if (error) setToast(error);
  }, [error]);

  function handleRetry(messageId: string) {
    const msg = messages.find((m) => m.id === messageId);
    if (msg) {
      setMessages((prev) => prev.filter((m) => m.id !== messageId));
      sendMessage(msg.content);
    }
  }

  async function handleFeedback(score: number, comment: string) {
    try {
      await submitFeedback(score, comment);
    } catch {
      setToast("Failed to submit feedback");
    }
  }

  if (loading || !activeConvId) {
    return (
      <div className="flex flex-col items-center justify-center h-full gap-md">
        <Spinner size={32} />
        <p className="text-sm text-slate">Starting conversation...</p>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full">
      {/* Top bar */}
      <div className="flex items-center justify-between px-lg py-md border-b border-border bg-surface">
        <div className="flex items-center gap-sm">
          <span
            className={`w-2 h-2 rounded-full ${
              status === "connected"
                ? "bg-success"
                : status === "reconnecting"
                  ? "bg-warning"
                  : "bg-error"
            }`}
          />
          <h2 className="font-heading text-base font-semibold text-navy">Support Chat</h2>
        </div>
        <button
          onClick={() => setShowFeedback(true)}
          className="text-sm text-slate hover:text-navy transition-colors cursor-pointer"
        >
          End conversation
        </button>
      </div>

      <ConnectionBanner status={status} />

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-lg">
        {messages.length === 0 && !isTyping && (
          <div className="flex items-center justify-center h-full">
            <p className="text-slate text-sm">Send a message to get started.</p>
          </div>
        )}

        {messages.map((msg) => (
          <MessageBubble
            key={msg.id}
            content={msg.content}
            role={msg.role}
            agent={msg.agent}
            timestamp={msg.timestamp}
            error={msg.error}
            onRetry={msg.error ? () => handleRetry(msg.id) : undefined}
          />
        ))}

        {isTyping && <TypingIndicator agent={typingAgent ?? undefined} />}

        {showFeedback && <FeedbackCard onSubmit={handleFeedback} />}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <ChatInput onSend={sendMessage} disabled={showFeedback} />

      {toast && <Toast message={toast} onClose={() => setToast(null)} />}
    </div>
  );
}
