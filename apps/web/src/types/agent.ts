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

export interface PipelineSession {
  session_id: string;
  project_name: string;
  root_folder: string;
  permissions: Record<string, boolean>;
  status: "setup" | "ready" | "running" | "paused" | "completed" | "error" | "stopped";
  pipeline_mode?: string;
  current_phase?: string | null;
  created_at: string;
  started_at: string | null;
}

export interface ChatMessage {
  id: number;
  session_id: string;
  role: "user" | "agent" | "system";
  agent_id: string | null;
  content: string;
  attachment_filename: string | null;
  attachment_content: string | null;
  created_at: string;
}

export interface AgentLog {
  id: number;
  session_id: string;
  agent_id: string;
  event_type: string;
  prompt_summary: string | null;
  input_tokens: number;
  output_tokens: number;
  total_tokens: number;
  duration_ms: number;
  model: string | null;
  created_at: string;
}

export type AgentDetailStepType =
  | "thinking" | "reasoning" | "tool_start" | "tool_done"
  | "tool_error" | "llm_response" | "conclusion" | "task_error";

export interface AgentDetailEvent {
  session_id: string;
  agent_id: string;
  step_type: AgentDetailStepType;
  timestamp: string;
  task_name?: string;
  plan?: string;
  tool_name?: string;
  tool_args?: string;
  output?: string;
  error?: string;
  response_preview?: string;
  task_prompt?: string;
  has_full_content?: boolean;
}

export interface ApprovalGate {
  id: number;
  session_id: string;
  phase_name: string;
  gate_type: "phase" | "analyst_question" | "file_review" | "gap_review";
  status: "pending" | "approved" | "rejected" | "modified";
  description: string | null;
  context_json: Record<string, unknown>;
  user_comment: string | null;
  decided_at: string | null;
  created_at: string;
}

export interface ApprovalRequest {
  session_id: string;
  gate_id: number;
  phase_name: string;
  gate_type: string;
  description: string;
  context: Record<string, unknown>;
}

export interface TokenSummary {
  total_input_tokens: number;
  total_output_tokens: number;
  total_tokens: number;
  by_agent: {
    agent_id: string;
    input_tokens: number;
    output_tokens: number;
    total_tokens: number;
    call_count: number;
  }[];
  by_model: {
    model: string;
    input_tokens: number;
    output_tokens: number;
    total_tokens: number;
    call_count: number;
  }[];
}
