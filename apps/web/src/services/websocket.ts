const WS_URL = import.meta.env.VITE_WS_URL || "ws://localhost:8000/ws/dashboard";

export type WSEventType = "agent_update" | "alert" | "message_trace" | "pipeline_status";

export interface WSMessage {
  type: WSEventType;
  data: Record<string, unknown>;
}

export function createWebSocket(
  onMessage: (msg: WSMessage) => void,
  onError?: (err: Event) => void
): WebSocket {
  const ws = new WebSocket(WS_URL);

  ws.onmessage = (event) => {
    try {
      const msg = JSON.parse(event.data) as WSMessage;
      onMessage(msg);
    } catch {
      console.error("Failed to parse WebSocket message:", event.data);
    }
  };

  ws.onerror = (err) => {
    console.error("WebSocket error:", err);
    onError?.(err);
  };

  ws.onclose = () => {
    // Auto-reconnect after 3 seconds
    setTimeout(() => {
      createWebSocket(onMessage, onError);
    }, 3000);
  };

  return ws;
}
