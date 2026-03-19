import { useState } from "react";
import type { Agent, AgentLog } from "../../types/agent";
import StatusBadge from "../common/StatusBadge";
import TokenMonitor from "./TokenMonitor";

interface Props {
  agents: Agent[];
  agentLogs: AgentLog[];
  sessionId?: string | null;
}

export default function AgentActivityPanel({ agents, agentLogs, sessionId }: Props) {
  const [expandedAgent, setExpandedAgent] = useState<string | null>(null);

  const active = agents.filter((a) => a.status === "ACTIVE");
  const withErrors = agents.filter((a) => a.status === "ERROR");

  // Group logs by agent
  const logsByAgent = agentLogs.reduce<Record<string, AgentLog[]>>((acc, log) => {
    if (!acc[log.agent_id]) acc[log.agent_id] = [];
    acc[log.agent_id].push(log);
    return acc;
  }, {});

  // Agents with any logs or activity, sorted: active first, then by last log time
  const relevantAgents = agents.filter(
    (a) => a.status === "ACTIVE" || a.status === "ERROR" || a.current_task || logsByAgent[a.agent_id]
  );

  // Total tokens
  const totalTokens = agentLogs.reduce((sum, l) => sum + l.total_tokens, 0);

  return (
    <div className="flex h-full flex-col">
      <div className="mb-3 flex items-center justify-between">
        <h3 className="text-sm font-semibold text-white">Mission Control</h3>
        <span className="text-xs text-dashboard-muted">
          {active.length} activo{active.length !== 1 ? "s" : ""}
        </span>
      </div>

      {/* Token Monitor */}
      {sessionId && (
        <div className="mb-2">
          <TokenMonitor sessionId={sessionId} refreshTrigger={agentLogs.length} />
        </div>
      )}

      {relevantAgents.length === 0 ? (
        <div className="flex flex-1 items-center justify-center">
          <div className="text-center">
            <div className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-full bg-dashboard-border">
              <svg className="h-6 w-6 text-dashboard-muted" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
                <circle cx="12" cy="12" r="10" />
                <path d="M12 6v6l4 2" />
              </svg>
            </div>
            <p className="text-sm text-dashboard-muted">Sin agentes activos</p>
            <p className="mt-1 text-xs text-dashboard-muted">
              Inicie el pipeline para ver la actividad
            </p>
          </div>
        </div>
      ) : (
        <div className="flex-1 space-y-2 overflow-y-auto">
          {relevantAgents.map((agent) => (
            <AgentActivityCard
              key={agent.agent_id}
              agent={agent}
              logs={logsByAgent[agent.agent_id] || []}
              expanded={expandedAgent === agent.agent_id}
              onToggle={() =>
                setExpandedAgent(expandedAgent === agent.agent_id ? null : agent.agent_id)
              }
            />
          ))}
        </div>
      )}

      {/* Summary footer */}
      <div className="mt-3 grid grid-cols-3 gap-2 border-t border-dashboard-border pt-3">
        <StatBox label="Activos" value={active.length} color="text-emerald-400" />
        <StatBox label="Errores" value={withErrors.length} color="text-red-400" />
        <StatBox
          label="Tokens"
          value={totalTokens > 1000 ? `${(totalTokens / 1000).toFixed(1)}k` : String(totalTokens)}
          color="text-blue-400"
        />
      </div>
    </div>
  );
}

function AgentActivityCard({
  agent,
  logs,
  expanded,
  onToggle,
}: {
  agent: Agent;
  logs: AgentLog[];
  expanded: boolean;
  onToggle: () => void;
}) {
  const agentTokens = logs.reduce((sum, l) => sum + l.total_tokens, 0);

  return (
    <div className="rounded-lg border border-dashboard-border bg-dashboard-bg">
      <div
        className="flex cursor-pointer items-center justify-between p-3"
        onClick={onToggle}
      >
        <div className="flex items-center gap-2 min-w-0">
          {agent.status === "ACTIVE" && (
            <span className="relative flex h-2 w-2">
              <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400 opacity-75" />
              <span className="relative inline-flex h-2 w-2 rounded-full bg-emerald-500" />
            </span>
          )}
          <span className="text-xs font-mono text-dashboard-muted">{agent.agent_id}</span>
          <span className="truncate text-xs font-semibold text-white">{agent.agent_name}</span>
        </div>
        <div className="flex items-center gap-2">
          {agentTokens > 0 && (
            <span className="text-xs text-blue-400 font-mono">
              {agentTokens > 1000 ? `${(agentTokens / 1000).toFixed(1)}k` : agentTokens} tok
            </span>
          )}
          <StatusBadge status={agent.status} />
          <svg
            className={`h-3 w-3 text-dashboard-muted transition-transform ${expanded ? "rotate-180" : ""}`}
            viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"
          >
            <path d="m6 9 6 6 6-6" />
          </svg>
        </div>
      </div>

      {agent.current_task && (
        <div className="mx-3 mb-2 rounded bg-dashboard-card p-2">
          <p className="text-xs text-white leading-relaxed">{agent.current_task}</p>
        </div>
      )}

      {expanded && (
        <div className="border-t border-dashboard-border">
          {/* Agent stats */}
          <div className="flex gap-4 px-3 py-2 text-xs text-dashboard-muted">
            <span>Tareas: {agent.tasks_completed}</span>
            {agent.error_count > 0 && (
              <span className="text-red-400">Errores: {agent.error_count}</span>
            )}
            <span>Tokens: {agentTokens.toLocaleString()}</span>
          </div>

          {/* LLM call log — console view */}
          {logs.length > 0 ? (
            <div className="max-h-60 overflow-y-auto border-t border-dashboard-border">
              {logs.map((log) => (
                <div
                  key={log.id}
                  className="border-b border-dashboard-border/50 px-3 py-2 last:border-b-0"
                >
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-mono text-purple-400">
                      {log.model || "llm"}
                    </span>
                    <div className="flex items-center gap-2 text-xs text-dashboard-muted">
                      <span className="text-blue-400">
                        {log.input_tokens}+{log.output_tokens}={log.total_tokens} tok
                      </span>
                      <span>{log.duration_ms}ms</span>
                      <span>{new Date(log.created_at).toLocaleTimeString()}</span>
                    </div>
                  </div>
                  {log.prompt_summary && (
                    <p className="mt-1 whitespace-pre-wrap text-xs text-dashboard-muted leading-relaxed">
                      {log.prompt_summary}
                    </p>
                  )}
                </div>
              ))}
            </div>
          ) : (
            <div className="px-3 py-4 text-center text-xs text-dashboard-muted">
              Sin registros de LLM aún
            </div>
          )}
        </div>
      )}
    </div>
  );
}

function StatBox({ label, value, color }: { label: string; value: number | string; color: string }) {
  return (
    <div className="rounded-md bg-dashboard-bg p-2 text-center">
      <p className={`text-lg font-bold ${color}`}>{value}</p>
      <p className="text-xs text-dashboard-muted">{label}</p>
    </div>
  );
}
