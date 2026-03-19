import StatusBadge from "../common/StatusBadge";
import type { Agent } from "../../types/agent";

interface Props {
  agent: Agent;
  onClick?: (agentId: string) => void;
  selected?: boolean;
}

export default function AgentCard({ agent, onClick, selected }: Props) {
  const layerLabel = agent.layer.replace("layer_", "L").replace("_", " ");

  return (
    <div
      className={`rounded-lg border p-4 transition-all ${
        selected
          ? "border-blue-500 bg-blue-500/10 ring-1 ring-blue-500"
          : "border-dashboard-border bg-dashboard-card hover:border-blue-500/50"
      } ${onClick ? "cursor-pointer" : ""}`}
      onClick={onClick ? () => onClick(agent.agent_id) : undefined}
    >
      <div className="flex items-start justify-between">
        <div>
          <p className="text-xs text-dashboard-muted">{agent.agent_id}</p>
          <h3 className="text-sm font-semibold text-white">{agent.agent_name}</h3>
          <p className="text-xs text-dashboard-muted">{layerLabel}</p>
        </div>
        <StatusBadge status={agent.status} />
      </div>
      {agent.current_task && (
        <p className="mt-2 truncate text-xs text-dashboard-muted" title={agent.current_task}>
          {agent.current_task}
        </p>
      )}
      <div className="mt-3 flex items-center justify-between text-xs text-dashboard-muted">
        <span>Tasks: {agent.tasks_completed}</span>
        {agent.error_count > 0 && (
          <span className="text-agent-error">Errors: {agent.error_count}</span>
        )}
      </div>
    </div>
  );
}
