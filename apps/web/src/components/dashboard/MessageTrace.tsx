import type { MessageTraceItem } from "../../types/agent";

interface Props {
  messages: MessageTraceItem[];
}

export default function MessageTrace({ messages }: Props) {
  return (
    <div className="space-y-4">
      <h2 className="text-lg font-semibold text-white">Message Trace</h2>
      {messages.length === 0 ? (
        <p className="text-sm text-dashboard-muted">No messages yet. Waiting for agent activity...</p>
      ) : (
        <div className="space-y-2">
          {messages.map((msg) => (
            <div
              key={msg.trace_id}
              className="flex items-center gap-4 rounded-lg border border-dashboard-border bg-dashboard-card px-4 py-3"
            >
              <span className="text-xs text-dashboard-muted">
                {new Date(msg.timestamp).toLocaleTimeString()}
              </span>
              <span className="text-xs font-medium text-blue-400">{msg.from_agent}</span>
              <span className="text-xs text-dashboard-muted">→</span>
              <span className="text-xs font-medium text-green-400">{msg.to_agent}</span>
              <span className="rounded bg-dashboard-bg px-2 py-0.5 text-xs text-dashboard-muted">
                {msg.message_type}
              </span>
              <span className="flex-1 truncate text-xs text-dashboard-text">{msg.summary}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
