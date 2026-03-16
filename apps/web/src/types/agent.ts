export type AgentStatus = "ACTIVE" | "IDLE" | "WAITING" | "ERROR" | "PAUSED" | "COMPLETED";

export interface Agent {
  agent_id: string;
  agent_name: string;
  layer: string;
  status: AgentStatus;
  current_task: string | null;
  started_at: string | null;
  last_heartbeat: string | null;
  error_count: number;
  tasks_completed: number;
}

export interface Alert {
  id: number;
  timestamp: string;
  level: "INFO" | "WARNING" | "ERROR" | "CRITICAL";
  agent_id: string | null;
  title: string;
  description: string;
  resolved: boolean;
}

export interface MessageTraceItem {
  trace_id: string;
  timestamp: string;
  from_agent: string;
  to_agent: string;
  message_type: string;
  summary: string;
  status: string;
}
