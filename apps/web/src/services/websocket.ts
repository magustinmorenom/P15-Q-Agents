const WS_URL = import.meta.env.VITE_WS_URL || "ws://localhost:8000/ws/dashboard";

export type WSEventType = "agent_update" | "alert" | "message_trace" | "pipeline_status" | "pipeline_chat" | "agent_log" | "agent_detail" | "approval_request";

export interface WSMessage {
  type: WSEventType;
  data: Record<string, unknown>;
}

export interface WebSocketHandle {
  close: () => void;
}

export function createWebSocket(
  onMessage: (msg: WSMessage) => void,
  onError?: (err: Event) => void
): WebSocketHandle {
  let disposed = false;
  let ws: WebSocket | null = null;
  let reconnectTimeout: ReturnType<typeof setTimeout> | null = null;
  let attempt = 0;

  function connect() {
    if (disposed) return;

    ws = new WebSocket(WS_URL);

    ws.onopen = () => {
      attempt = 0;
    };

    ws.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data) as WSMessage;
        onMessage(msg);
      } catch {
        console.error("Failed to parse WebSocket message:", event.data);
      }
    };

    ws.onerror = (err) => {
      onError?.(err);
    };

    ws.onclose = () => {
      if (disposed) return;
      // Exponential backoff: 3s, 6s, 12s, max 30s
      const delay = Math.min(3000 * Math.pow(2, attempt), 30000);
      attempt++;
      reconnectTimeout = setTimeout(connect, delay);
    };
  }

  connect();

  return {
    close() {
      disposed = true;
      if (reconnectTimeout) clearTimeout(reconnectTimeout);
      ws?.close();
    },
  };
}
