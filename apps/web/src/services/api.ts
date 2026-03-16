import type { Agent, Alert, MessageTraceItem } from "../types/agent";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function apiFetch<T>(path: string): Promise<T> {
  const response = await fetch(`${API_URL}${path}`);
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
