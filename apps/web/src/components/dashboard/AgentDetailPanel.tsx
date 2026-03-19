import { useEffect, useRef } from "react";
import type { Agent, AgentDetailEvent, AgentDetailStepType } from "../../types/agent";
import StatusBadge from "../common/StatusBadge";

interface Props {
  agent: Agent;
  events: AgentDetailEvent[];
  onClose: () => void;
}

const STEP_CONFIG: Record<AgentDetailStepType, { label: string; color: string; icon: string }> = {
  thinking:     { label: "Iniciando ejecucion", color: "text-cyan-400",    icon: "M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" },
  reasoning:    { label: "Plan de razonamiento", color: "text-yellow-400",  icon: "M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-3 7h3m-3 4h3m-6-4h.01M9 16h.01" },
  tool_start:   { label: "Herramienta",         color: "text-purple-400",  icon: "M11.42 15.17l-1.42 1.42a4.98 4.98 0 01-7.07-7.07l1.42-1.42M15.17 11.42l1.42-1.42a4.98 4.98 0 017.07 7.07l-1.42 1.42M8.5 15.5l7-7" },
  tool_done:    { label: "Resultado",           color: "text-green-400",   icon: "M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" },
  tool_error:   { label: "Error herramienta",   color: "text-red-400",     icon: "M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" },
  llm_response: { label: "Respuesta LLM",       color: "text-blue-400",    icon: "M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" },
  conclusion:   { label: "Conclusion",           color: "text-emerald-400", icon: "M5 13l4 4L19 7" },
  task_error:   { label: "Tarea fallida",        color: "text-red-400",     icon: "M10 14l2-2m0 0l2-2m-2 2l-2-2m2 2l2 2m7-2a9 9 0 11-18 0 9 9 0 0118 0z" },
};

function getEventContent(event: AgentDetailEvent): string | null {
  switch (event.step_type) {
    case "thinking":     return event.task_prompt || null;
    case "reasoning":    return event.plan || null;
    case "tool_start":   return event.tool_args ? `${event.tool_name}: ${event.tool_args}` : event.tool_name || null;
    case "tool_done":    return event.output || null;
    case "tool_error":   return event.error ? `${event.tool_name}: ${event.error}` : null;
    case "llm_response": return event.response_preview || null;
    case "conclusion":   return event.output || null;
    case "task_error":   return event.error || null;
    default:             return null;
  }
}

function formatTime(ts: string): string {
  try {
    return new Date(ts).toLocaleTimeString();
  } catch {
    return ts;
  }
}

export default function AgentDetailPanel({ agent, events, onClose }: Props) {
  const scrollRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom on new events
  useEffect(() => {
    const el = scrollRef.current;
    if (el) {
      el.scrollTop = el.scrollHeight;
    }
  }, [events.length]);

  // Stats
  const toolUses = events.filter((e) => e.step_type === "tool_start").length;
  const llmCalls = events.filter((e) => e.step_type === "llm_response").length;

  return (
    <div className="flex h-full flex-col">
      {/* Header */}
      <div className="mb-3 flex items-center justify-between">
        <div className="min-w-0">
          <div className="flex items-center gap-2">
            <h3 className="truncate text-sm font-semibold text-white">{agent.agent_name}</h3>
            <StatusBadge status={agent.status} />
          </div>
          <p className="text-xs font-mono text-dashboard-muted">{agent.agent_id}</p>
        </div>
        <button
          onClick={onClose}
          className="ml-2 shrink-0 rounded p-1 text-dashboard-muted transition-colors hover:bg-dashboard-border hover:text-white"
        >
          <svg className="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <path d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>

      {/* Current task */}
      {agent.current_task && (
        <div className="mb-3 rounded-md bg-dashboard-bg p-2">
          <p className="text-xs text-dashboard-muted">Tarea actual</p>
          <p className="mt-0.5 text-xs text-white leading-relaxed">{agent.current_task}</p>
        </div>
      )}

      {/* Event stream */}
      {events.length === 0 ? (
        <div className="flex flex-1 items-center justify-center">
          <div className="text-center">
            <div className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-full bg-dashboard-border">
              <svg className="h-6 w-6 text-dashboard-muted" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
                <path d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
            </div>
            <p className="text-sm text-dashboard-muted">Sin actividad registrada</p>
            <p className="mt-1 text-xs text-dashboard-muted">
              Los eventos apareceran cuando el agente se active
            </p>
          </div>
        </div>
      ) : (
        <div ref={scrollRef} className="flex-1 space-y-1.5 overflow-y-auto">
          {events.map((event, idx) => {
            const config = STEP_CONFIG[event.step_type];
            const content = getEventContent(event);
            return (
              <div
                key={`${event.timestamp}-${idx}`}
                className="rounded-md border border-dashboard-border bg-dashboard-bg p-2"
              >
                <div className="flex items-center gap-2">
                  <svg
                    className={`h-3.5 w-3.5 shrink-0 ${config.color}`}
                    viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"
                  >
                    <path d={config.icon} strokeLinecap="round" strokeLinejoin="round" />
                  </svg>
                  <span className={`text-xs font-medium ${config.color}`}>{config.label}</span>
                  {event.tool_name && event.step_type !== "tool_error" && (
                    <span className="truncate text-xs font-mono text-dashboard-muted">{event.tool_name}</span>
                  )}
                  <span className="ml-auto shrink-0 text-xs text-dashboard-muted">
                    {formatTime(event.timestamp)}
                  </span>
                </div>
                {content && (
                  <pre className="mt-1.5 whitespace-pre-wrap text-xs text-dashboard-muted leading-relaxed line-clamp-6">
                    {content}
                  </pre>
                )}
              </div>
            );
          })}
        </div>
      )}

      {/* Footer stats */}
      <div className="mt-3 grid grid-cols-3 gap-2 border-t border-dashboard-border pt-3">
        <div className="rounded-md bg-dashboard-bg p-2 text-center">
          <p className="text-lg font-bold text-cyan-400">{events.length}</p>
          <p className="text-xs text-dashboard-muted">Pasos</p>
        </div>
        <div className="rounded-md bg-dashboard-bg p-2 text-center">
          <p className="text-lg font-bold text-purple-400">{toolUses}</p>
          <p className="text-xs text-dashboard-muted">Tools</p>
        </div>
        <div className="rounded-md bg-dashboard-bg p-2 text-center">
          <p className="text-lg font-bold text-blue-400">{llmCalls}</p>
          <p className="text-xs text-dashboard-muted">LLM</p>
        </div>
      </div>
    </div>
  );
}
