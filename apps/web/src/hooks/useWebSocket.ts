import { useEffect, useRef, useState } from "react";
import type { Alert, MessageTraceItem } from "../types/agent";
import { createWebSocket, type WSMessage } from "../services/websocket";

export function useWebSocket() {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [messages, setMessages] = useState<MessageTraceItem[]>([]);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    const handleMessage = (msg: WSMessage) => {
      switch (msg.type) {
        case "alert":
          setAlerts((prev) => [msg.data as unknown as Alert, ...prev].slice(0, 100));
          break;
        case "message_trace":
          setMessages((prev) => [msg.data as unknown as MessageTraceItem, ...prev].slice(0, 200));
          break;
      }
    };

    wsRef.current = createWebSocket(handleMessage);

    return () => {
      wsRef.current?.close();
    };
  }, []);

  return { alerts, messages };
}
