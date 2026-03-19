import type { Agent, AgentLog, Alert, ApprovalGate, ChatMessage, MessageTraceItem, PipelineSession, TokenSummary } from "../types/agent";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, options);
  if (!response.ok) {
    throw new Error(`API error: ${response.status} ${response.statusText}`);
  }
  return response.json();
}

export function fetchAgents(): Promise<Agent[]> {
  return apiFetch<Agent[]>("/agents/");
}

export function fetchAgent(agentId: string): Promise<Agent> {
  return apiFetch<Agent>(`/agents/${agentId}`);
}

export function fetchMessages(limit = 50): Promise<MessageTraceItem[]> {
  return apiFetch<MessageTraceItem[]>(`/messages/?limit=${limit}`);
}

export function fetchPipelineStatus() {
  return apiFetch("/pipeline/status");
}

export function fetchAlerts(): Promise<Alert[]> {
  return apiFetch<Alert[]>("/alerts/");
}

// --- Pipeline Sessions ---

export function createPipelineSession(data: {
  project_name: string;
  root_folder: string;
  permissions: Record<string, boolean>;
}): Promise<PipelineSession> {
  return apiFetch<PipelineSession>("/pipeline/sessions", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
}

export function fetchPipelineSessions(): Promise<PipelineSession[]> {
  return apiFetch<PipelineSession[]>("/pipeline/sessions");
}

export function fetchPipelineSession(sessionId: string): Promise<PipelineSession> {
  return apiFetch<PipelineSession>(`/pipeline/sessions/${sessionId}`);
}

export function fetchChatMessages(sessionId: string): Promise<ChatMessage[]> {
  return apiFetch<ChatMessage[]>(`/pipeline/sessions/${sessionId}/messages`);
}

export function sendChatMessage(
  sessionId: string,
  data: { content: string; attachment_filename?: string; attachment_content?: string },
): Promise<ChatMessage> {
  return apiFetch<ChatMessage>(`/pipeline/sessions/${sessionId}/messages`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
}

export async function uploadMdFile(sessionId: string, file: File): Promise<ChatMessage> {
  const formData = new FormData();
  formData.append("file", file);
  const response = await fetch(`${API_URL}/pipeline/sessions/${sessionId}/upload`, {
    method: "POST",
    body: formData,
  });
  if (!response.ok) {
    throw new Error(`API error: ${response.status} ${response.statusText}`);
  }
  return response.json();
}

export function startPipeline(sessionId: string, mode: string = "normal"): Promise<PipelineSession> {
  return apiFetch<PipelineSession>(`/pipeline/sessions/${sessionId}/start`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ mode }),
  });
}

export function pausePipeline(sessionId: string): Promise<PipelineSession> {
  return apiFetch<PipelineSession>(`/pipeline/sessions/${sessionId}/pause`, {
    method: "POST",
  });
}

export function resumePipeline(sessionId: string): Promise<PipelineSession> {
  return apiFetch<PipelineSession>(`/pipeline/sessions/${sessionId}/resume`, {
    method: "POST",
  });
}

export function resumeFromCheckpoint(sessionId: string): Promise<PipelineSession> {
  return apiFetch<PipelineSession>(`/pipeline/sessions/${sessionId}/resume-checkpoint`, {
    method: "POST",
  });
}

export function stopPipeline(sessionId: string): Promise<PipelineSession> {
  return apiFetch<PipelineSession>(`/pipeline/sessions/${sessionId}/stop`, {
    method: "POST",
  });
}

export function fetchAgentLogs(sessionId: string, agentId?: string): Promise<AgentLog[]> {
  const params = agentId ? `?agent_id=${agentId}` : "";
  return apiFetch<AgentLog[]>(`/pipeline/sessions/${sessionId}/logs${params}`);
}

// --- Approval Gates ---

export function submitApproval(
  sessionId: string,
  gateId: number,
  decision: "approved" | "rejected" | "modified",
  comment?: string,
): Promise<{ status: string; gate_id: number; decision: string }> {
  return apiFetch(`/pipeline/sessions/${sessionId}/approve`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ gate_id: gateId, decision, comment }),
  });
}

export function fetchGates(sessionId: string): Promise<ApprovalGate[]> {
  return apiFetch<ApprovalGate[]>(`/pipeline/sessions/${sessionId}/gates`);
}

export function fetchPendingGate(sessionId: string): Promise<{ gate: ApprovalGate | null }> {
  return apiFetch<{ gate: ApprovalGate | null }>(`/pipeline/sessions/${sessionId}/gates/pending`);
}

// --- Execution Logs ---

export function fetchExecutionLogs(
  sessionId: string,
  params?: { event_type?: string; agent_id?: string; phase?: string; limit?: number; offset?: number },
) {
  const searchParams = new URLSearchParams();
  if (params?.event_type) searchParams.set("event_type", params.event_type);
  if (params?.agent_id) searchParams.set("agent_id", params.agent_id);
  if (params?.phase) searchParams.set("phase", params.phase);
  if (params?.limit) searchParams.set("limit", String(params.limit));
  if (params?.offset) searchParams.set("offset", String(params.offset));
  const qs = searchParams.toString();
  return apiFetch(`/pipeline/sessions/${sessionId}/execution-logs${qs ? `?${qs}` : ""}`);
}

export function fetchExecutionLogDetail(sessionId: string, logId: number) {
  return apiFetch(`/pipeline/sessions/${sessionId}/execution-logs/${logId}`);
}

export function fetchTokenSummary(sessionId: string): Promise<TokenSummary> {
  return apiFetch<TokenSummary>(`/pipeline/sessions/${sessionId}/token-summary`);
}

export function exportExecutionLogs(sessionId: string) {
  return apiFetch(`/pipeline/sessions/${sessionId}/execution-logs/export`);
}
