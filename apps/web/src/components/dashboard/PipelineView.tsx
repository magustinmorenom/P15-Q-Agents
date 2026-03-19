import type { Agent } from "../../types/agent";
import { LAYERS } from "../../types/pipeline";
import StatusBadge from "../common/StatusBadge";

interface Props {
  agents: Agent[];
  onAgentClick?: (agentId: string) => void;
  selectedAgentId?: string | null;
}

export default function PipelineView({ agents, onAgentClick, selectedAgentId }: Props) {
  const agentMap = Object.fromEntries(agents.map((a) => [a.agent_id, a]));

  return (
    <div className="space-y-4">
      <h2 className="text-lg font-semibold text-white">Pipeline View</h2>
      <div className="flex flex-col gap-2">
        {LAYERS.map((layer, i) => (
          <div key={layer.id} className="flex items-center gap-3">
            {/* Layer label */}
            <div className="w-32 shrink-0 text-right">
              <span className="text-xs font-medium text-dashboard-muted">{layer.name}</span>
            </div>

            {/* Connector */}
            {i > 0 && <div className="h-px w-4 bg-dashboard-border" />}

            {/* Agents in this layer */}
            <div className="flex flex-wrap gap-2">
              {layer.agents.map((agentId) => {
                const agent = agentMap[agentId];
                if (!agent) return null;
                const isSelected = selectedAgentId === agentId;
                return (
                  <div
                    key={agentId}
                    className={`flex items-center gap-2 rounded-lg border px-3 py-2 transition-all ${
                      isSelected
                        ? "border-blue-500 bg-blue-500/10"
                        : "border-dashboard-border bg-dashboard-card hover:border-blue-500/50"
                    } ${onAgentClick ? "cursor-pointer" : ""}`}
                    onClick={onAgentClick ? () => onAgentClick(agentId) : undefined}
                  >
                    <span className="text-xs text-white">{agent.agent_name}</span>
                    <StatusBadge status={agent.status} />
                  </div>
                );
              })}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
