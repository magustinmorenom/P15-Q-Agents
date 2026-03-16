import type { AgentStatus } from "../../types/agent";

const STATUS_CONFIG: Record<AgentStatus, { color: string; label: string }> = {
  ACTIVE: { color: "bg-agent-active", label: "Active" },
  IDLE: { color: "bg-agent-idle", label: "Idle" },
  WAITING: { color: "bg-agent-waiting", label: "Waiting" },
  ERROR: { color: "bg-agent-error", label: "Error" },
  PAUSED: { color: "bg-agent-paused", label: "Paused" },
  COMPLETED: { color: "bg-agent-completed", label: "Completed" },
};

interface Props {
  status: AgentStatus;
}

export default function StatusBadge({ status }: Props) {
  const config = STATUS_CONFIG[status] || STATUS_CONFIG.IDLE;
  return (
    <span className={`inline-flex items-center gap-1.5 rounded-full px-2 py-0.5 text-xs font-medium text-white ${config.color}`}>
      <span className={`h-1.5 w-1.5 rounded-full bg-white ${status === "ACTIVE" ? "animate-pulse" : ""}`} />
      {config.label}
    </span>
  );
}
