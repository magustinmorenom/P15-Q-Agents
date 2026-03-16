import { useEffect, useState } from "react";
import type { Agent } from "../types/agent";
import { fetchAgents } from "../services/api";

export function useAgentState(pollIntervalMs = 5000) {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let mounted = true;

    const poll = async () => {
      try {
        const data = await fetchAgents();
        if (mounted) {
          setAgents(data);
          setLoading(false);
          setError(null);
        }
      } catch (err) {
        if (mounted) {
          setError(err instanceof Error ? err.message : "Failed to fetch agents");
          setLoading(false);
        }
      }
    };

    poll();
    const interval = setInterval(poll, pollIntervalMs);

    return () => {
      mounted = false;
      clearInterval(interval);
    };
  }, [pollIntervalMs]);

  return { agents, loading, error };
}
