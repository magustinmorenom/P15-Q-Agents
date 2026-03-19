import { useEffect, useState } from "react";
import type { TokenSummary } from "../../types/agent";
import { fetchTokenSummary } from "../../services/api";

interface Props {
  sessionId: string | null;
  refreshTrigger?: number; // increment to force refresh
}

// Rough pricing per 1M tokens (USD)
const PRICING: Record<string, { input: number; output: number }> = {
  "anthropic/claude-opus-4-6": { input: 15, output: 75 },
  "anthropic/claude-sonnet-4-6": { input: 3, output: 15 },
  "dry_run/cheap": { input: 0, output: 0 },
  "mock/template": { input: 0, output: 0 },
};

function estimateCost(model: string, inputTokens: number, outputTokens: number): number {
  const p = PRICING[model] || { input: 15, output: 75 }; // default to Opus pricing
  return (inputTokens / 1_000_000) * p.input + (outputTokens / 1_000_000) * p.output;
}

function formatTokens(n: number): string {
  if (n >= 1_000_000) return `${(n / 1_000_000).toFixed(1)}M`;
  if (n >= 1_000) return `${(n / 1_000).toFixed(1)}k`;
  return String(n);
}

export default function TokenMonitor({ sessionId, refreshTrigger }: Props) {
  const [summary, setSummary] = useState<TokenSummary | null>(null);
  const [collapsed, setCollapsed] = useState(true);

  useEffect(() => {
    if (!sessionId) return;
    let cancelled = false;
    const load = async () => {
      try {
        const data = await fetchTokenSummary(sessionId);
        if (!cancelled) setSummary(data);
      } catch {
        // ignore
      }
    };
    load();
    const interval = setInterval(load, 10000); // refresh every 10s
    return () => {
      cancelled = true;
      clearInterval(interval);
    };
  }, [sessionId, refreshTrigger]);

  if (!summary || summary.total_tokens === 0) return null;

  const totalCost = summary.by_model.reduce(
    (sum, m) => sum + estimateCost(m.model, m.input_tokens, m.output_tokens),
    0,
  );

  return (
    <div className="rounded-lg border border-dashboard-border bg-dashboard-bg">
      <div
        className="flex cursor-pointer items-center justify-between p-3"
        onClick={() => setCollapsed(!collapsed)}
      >
        <div className="flex items-center gap-2">
          <svg className="h-4 w-4 text-blue-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <circle cx="12" cy="12" r="10" />
            <path d="M12 6v6l4 2" />
          </svg>
          <span className="text-xs font-semibold text-white">Tokens</span>
        </div>
        <div className="flex items-center gap-3">
          <span className="font-mono text-xs text-blue-400">{formatTokens(summary.total_tokens)}</span>
          <span className="font-mono text-xs text-emerald-400">${totalCost.toFixed(2)}</span>
          <svg
            className={`h-3 w-3 text-dashboard-muted transition-transform ${collapsed ? "" : "rotate-180"}`}
            viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"
          >
            <path d="m6 9 6 6 6-6" />
          </svg>
        </div>
      </div>

      {!collapsed && (
        <div className="border-t border-dashboard-border px-3 pb-3">
          {/* Totals */}
          <div className="mt-2 grid grid-cols-3 gap-2">
            <div className="rounded bg-dashboard-card p-2 text-center">
              <p className="font-mono text-sm font-bold text-blue-400">{formatTokens(summary.total_input_tokens)}</p>
              <p className="text-xs text-dashboard-muted">Input</p>
            </div>
            <div className="rounded bg-dashboard-card p-2 text-center">
              <p className="font-mono text-sm font-bold text-purple-400">{formatTokens(summary.total_output_tokens)}</p>
              <p className="text-xs text-dashboard-muted">Output</p>
            </div>
            <div className="rounded bg-dashboard-card p-2 text-center">
              <p className="font-mono text-sm font-bold text-emerald-400">${totalCost.toFixed(2)}</p>
              <p className="text-xs text-dashboard-muted">Costo est.</p>
            </div>
          </div>

          {/* By model */}
          {summary.by_model.length > 0 && (
            <div className="mt-3">
              <p className="mb-1 text-xs font-semibold text-dashboard-muted">Por modelo</p>
              {summary.by_model.map((m) => {
                const cost = estimateCost(m.model, m.input_tokens, m.output_tokens);
                return (
                  <div key={m.model} className="flex items-center justify-between py-1">
                    <span className="truncate text-xs text-purple-400 font-mono">{m.model}</span>
                    <div className="flex items-center gap-2 text-xs text-dashboard-muted">
                      <span>{formatTokens(m.total_tokens)} tok</span>
                      <span>{m.call_count} calls</span>
                      <span className="text-emerald-400">${cost.toFixed(2)}</span>
                    </div>
                  </div>
                );
              })}
            </div>
          )}

          {/* By agent (top 5) */}
          {summary.by_agent.length > 0 && (
            <div className="mt-3">
              <p className="mb-1 text-xs font-semibold text-dashboard-muted">Por agente (top 5)</p>
              {summary.by_agent.slice(0, 5).map((a) => (
                <div key={a.agent_id} className="flex items-center justify-between py-1">
                  <span className="text-xs font-mono text-white">{a.agent_id}</span>
                  <div className="flex items-center gap-2 text-xs text-dashboard-muted">
                    <span className="text-blue-400">{formatTokens(a.total_tokens)}</span>
                    <span>{a.call_count} calls</span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
