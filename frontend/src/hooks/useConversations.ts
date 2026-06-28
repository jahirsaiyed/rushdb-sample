import { useCallback, useState } from "react";
import { api } from "../lib/api";

interface Conversation {
  conversation_id: string;
  customer_id: string;
  channel: string;
}

export function useConversations() {
  const [activeConvId, setActiveConvId] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const startConversation = useCallback(async (customerId: string) => {
    setLoading(true);
    setError(null);
    try {
      const conv = await api.post<Conversation>("/conversations/", {
        customer_id: customerId,
        channel: "websocket",
      });
      setActiveConvId(conv.conversation_id);
      return conv.conversation_id;
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to start conversation");
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const submitFeedback = useCallback(
    async (score: number, comment: string) => {
      if (!activeConvId) return;
      await api.post(`/conversations/${activeConvId}/feedback`, { score, comment });
    },
    [activeConvId],
  );

  return { activeConvId, setActiveConvId, loading, error, startConversation, submitFeedback };
}
