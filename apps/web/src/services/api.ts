import type { Agent, AgentLog, Alert, ChatMessage, MessageTraceItem, PipelineSession } from "../types/agent";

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

export function startPipeline(sessionId: string): Promise<PipelineSession> {
  return apiFetch<PipelineSession>(`/pipeline/sessions/${sessionId}/start`, {
    method: "POST",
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

export function stopPipeline(sessionId: string): Promise<PipelineSession> {
  return apiFetch<PipelineSession>(`/pipeline/sessions/${sessionId}/stop`, {
    method: "POST",
  });
}

export function fetchAgentLogs(sessionId: string, agentId?: string): Promise<AgentLog[]> {
  const params = agentId ? `?agent_id=${agentId}` : "";
  return apiFetch<AgentLog[]>(`/pipeline/sessions/${sessionId}/logs${params}`);
}
