import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { api } from "../lib/api";
import { useAuth } from "../hooks/useAuth";
import { Card, Chip, Spinner } from "../components/ui";
import { MessageBubble } from "../components/chat";

interface ConversationSummary {
  conversation_id: string;
  customer_id: string;
  messages: Array<{ role: string; content: string }>;
}

export default function History() {
  const { id } = useParams();

  if (id) return <TranscriptView convId={id} />;
  return <ConversationList />;
}

function ConversationList() {
  const { customerId } = useAuth();
  const navigate = useNavigate();
  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!customerId) return;

    async function load() {
      setLoading(true);
      try {
        // The backend doesn't have a list-all endpoint, so we show a helpful empty state.
        // In a real app, you'd have GET /conversations?customer_id={id}
        setConversations([]);
      } catch (e) {
        setError(e instanceof Error ? e.message : "Failed to load");
      } finally {
        setLoading(false);
      }
    }

    load();
  }, [customerId]);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <Spinner size={32} />
      </div>
    );
  }

  return (
    <div className="p-xl max-w-3xl mx-auto">
      <h1 className="font-heading text-2xl font-bold text-navy mb-lg">Conversation History</h1>

      {error && <p className="text-sm text-error mb-md">{error}</p>}

      {conversations.length === 0 ? (
        <Card>
          <p className="text-slate text-sm text-center">
            No conversations yet. Start one from the Chat page!
          </p>
        </Card>
      ) : (
        <div className="flex flex-col gap-md">
          {conversations.map((conv) => (
            <Card
              key={conv.conversation_id}
              className="cursor-pointer hover:shadow-md transition-shadow"
              onClick={() => navigate(`/history/${conv.conversation_id}`)}
            >
              <div className="flex items-start justify-between">
                <div className="flex-1 min-w-0">
                  <p className="text-sm text-navy font-medium truncate">
                    {conv.messages[0]?.content ?? "Empty conversation"}
                  </p>
                  <p className="text-xs text-slate mt-1">
                    {conv.messages.length} messages
                  </p>
                </div>
                <Chip variant={conv.messages.length > 0 ? "success" : "filter"}>
                  {conv.messages.length > 0 ? "Active" : "Empty"}
                </Chip>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}

function TranscriptView({ convId }: { convId: string }) {
  const navigate = useNavigate();
  const [conversation, setConversation] = useState<ConversationSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      setLoading(true);
      try {
        const data = await api.get<ConversationSummary>(`/conversations/${convId}`);
        setConversation(data);
      } catch (e) {
        setError(e instanceof Error ? e.message : "Failed to load conversation");
      } finally {
        setLoading(false);
      }
    }

    load();
  }, [convId]);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <Spinner size={32} />
      </div>
    );
  }

  if (error || !conversation) {
    return (
      <div className="p-xl">
        <p className="text-error text-sm">{error ?? "Conversation not found"}</p>
        <button onClick={() => navigate("/history")} className="text-sm text-teal mt-md cursor-pointer">
          Back to history
        </button>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full">
      <div className="flex items-center gap-sm px-lg py-md border-b border-border bg-surface">
        <button
          onClick={() => navigate("/history")}
          className="text-sm text-teal hover:text-teal-hover cursor-pointer"
        >
          ← Back
        </button>
        <h2 className="font-heading text-base font-semibold text-navy">
          Conversation {convId.slice(0, 8)}...
        </h2>
      </div>
      <div className="flex-1 overflow-y-auto p-lg">
        {conversation.messages.map((msg, i) => (
          <MessageBubble
            key={i}
            content={msg.content}
            role={msg.role as "user" | "assistant"}
          />
        ))}
        {conversation.messages.length === 0 && (
          <p className="text-slate text-sm text-center">No messages in this conversation.</p>
        )}
      </div>
    </div>
  );
}
