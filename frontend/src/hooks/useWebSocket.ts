import { useCallback, useEffect, useRef, useState } from "react";
import { getToken } from "../lib/auth";
import { api } from "../lib/api";
import type { ConnectionStatus } from "../components/chat";

export interface ChatMessage {
  id: string;
  content: string;
  role: "user" | "assistant";
  agent?: string;
  timestamp: string;
  error?: boolean;
}

export function useWebSocket(convId: string | null) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [status, setStatus] = useState<ConnectionStatus>("disconnected");
  const [isTyping, setIsTyping] = useState(false);
  const [typingAgent, setTypingAgent] = useState<string | null>(null);

  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimer = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
  const reconnectDelay = useRef(1000);
  const chunkBuffer = useRef("");

  const connect = useCallback(() => {
    if (!convId) return;

    const token = getToken();
    if (!token) return;

    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const host = window.location.host;
    const ws = new WebSocket(`${protocol}//${host}/ws/v1/conversations/${convId}?token=${token}`);

    ws.onopen = () => {
      setStatus("connected");
      reconnectDelay.current = 1000;
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);

        switch (data.type) {
          case "typing":
            setIsTyping(true);
            setTypingAgent(data.agent ?? null);
            break;

          case "chunk":
            chunkBuffer.current += (chunkBuffer.current ? " " : "") + data.content;
            break;

          case "done": {
            setIsTyping(false);
            setTypingAgent(null);
            const fullContent = chunkBuffer.current;
            chunkBuffer.current = "";
            setMessages((prev) => [
              ...prev,
              {
                id: data.message_id,
                content: fullContent,
                role: "assistant",
                agent: data.metadata?.agent,
                timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
              },
            ]);
            break;
          }

          case "error":
            setIsTyping(false);
            setTypingAgent(null);
            break;
        }
      } catch {
        // Ignore malformed messages
      }
    };

    ws.onclose = () => {
      setStatus("reconnecting");
      reconnectTimer.current = setTimeout(() => {
        reconnectDelay.current = Math.min(reconnectDelay.current * 2, 30000);
        connect();
      }, reconnectDelay.current);
    };

    ws.onerror = () => {
      ws.close();
    };

    wsRef.current = ws;
  }, [convId]);

  useEffect(() => {
    connect();
    return () => {
      clearTimeout(reconnectTimer.current);
      wsRef.current?.close();
    };
  }, [connect]);

  const sendMessage = useCallback(
    async (content: string) => {
      if (!convId) return;

      const userMsg: ChatMessage = {
        id: crypto.randomUUID(),
        content,
        role: "user",
        timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
      };
      setMessages((prev) => [...prev, userMsg]);

      // Try WebSocket first
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({ type: "message", content }));
        return;
      }

      // REST fallback
      setStatus("disconnected");
      setIsTyping(true);
      try {
        const res = await api.post<{
          message_id: string;
          content: string;
          agent: string;
        }>(`/conversations/${convId}/messages`, { content });

        setMessages((prev) => [
          ...prev,
          {
            id: res.message_id,
            content: res.content,
            role: "assistant",
            agent: res.agent,
            timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
          },
        ]);
      } catch {
        setMessages((prev) =>
          prev.map((m) => (m.id === userMsg.id ? { ...m, error: true } : m)),
        );
      } finally {
        setIsTyping(false);
      }
    },
    [convId],
  );

  return { messages, status, isTyping, typingAgent, sendMessage, setMessages };
}
