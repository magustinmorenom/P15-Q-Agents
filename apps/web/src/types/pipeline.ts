export interface PipelineStatus {
  status_counts: Record<string, number>;
  active_agents: { id: string; name: string; task: string | null }[];
  total_agents: number;
  unresolved_alerts: number;
}

export interface Layer {
  id: string;
  name: string;
  agents: string[];
}

export const LAYERS: Layer[] = [
  { id: "layer_01", name: "Observabilidad", agents: ["agent_001"] },
  { id: "layer_02", name: "Gobierno", agents: ["agent_002", "agent_003", "agent_004", "agent_005"] },
  { id: "layer_03", name: "Solucion", agents: ["agent_006", "agent_007"] },
  { id: "layer_04", name: "Discovery", agents: ["agent_008", "agent_009", "agent_010", "agent_011"] },
  { id: "layer_05", name: "Diseno", agents: ["agent_012", "agent_013", "agent_014"] },
  { id: "layer_06", name: "Bootstrap", agents: ["agent_015"] },
  { id: "layer_07", name: "Ejecucion", agents: ["agent_016", "agent_017", "agent_018", "agent_020"] },
  { id: "layer_08", name: "Datos", agents: ["agent_019"] },
  { id: "layer_09", name: "Control", agents: ["agent_021", "agent_022", "agent_023", "agent_024"] },
  { id: "layer_10", name: "Entrega", agents: ["agent_025", "agent_026"] },
  { id: "transversal", name: "Contexto", agents: ["agent_027"] },
];
