import AgentCard from "./AgentCard";
import type { Agent } from "../../types/agent";
import { LAYERS } from "../../types/pipeline";

interface Props {
  agents: Agent[];
  onAgentClick?: (agentId: string) => void;
  selectedAgentId?: string | null;
}

export default function AgentGrid({ agents, onAgentClick, selectedAgentId }: Props) {
  const agentMap = Object.fromEntries(agents.map((a) => [a.agent_id, a]));

  return (
    <div className="space-y-6">
      <h2 className="text-lg font-semibold text-white">Agent Grid</h2>
      {LAYERS.map((layer) => (
        <div key={layer.id}>
          <h3 className="mb-2 text-sm font-medium text-dashboard-muted">
            {layer.name} ({layer.agents.length} agent{layer.agents.length > 1 ? "s" : ""})
          </h3>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
            {layer.agents.map((agentId) => {
              const agent = agentMap[agentId];
              return agent ? (
                <AgentCard
                  key={agentId}
                  agent={agent}
                  onClick={onAgentClick}
                  selected={selectedAgentId === agentId}
                />
              ) : (
                <div key={agentId} className="rounded-lg border border-dashed border-dashboard-border p-4 text-center text-xs text-dashboard-muted">
                  {agentId} — loading...
                </div>
              );
            })}
          </div>
        </div>
      ))}
    </div>
  );
}
