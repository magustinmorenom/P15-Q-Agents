import type { Alert } from "../../types/agent";

interface Props {
  alerts: Alert[];
}

const LEVEL_STYLES: Record<string, string> = {
  INFO: "border-blue-500/30 bg-blue-500/10",
  WARNING: "border-yellow-500/30 bg-yellow-500/10",
  ERROR: "border-red-500/30 bg-red-500/10",
  CRITICAL: "border-red-600/50 bg-red-600/20",
};

const LEVEL_LABELS: Record<string, string> = {
  INFO: "INFO",
  WARNING: "WARN",
  ERROR: "ERR",
  CRITICAL: "CRIT",
};

export default function AlertPanel({ alerts }: Props) {
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold text-white">Alerts</h2>
        <span className="text-xs text-dashboard-muted">
          {alerts.filter((a) => !a.resolved).length} unresolved
        </span>
      </div>
      {alerts.length === 0 ? (
        <p className="text-sm text-dashboard-muted">No alerts. System is healthy.</p>
      ) : (
        <div className="space-y-2">
          {alerts.map((alert, i) => (
            <div
              key={alert.id ?? i}
              className={`rounded-lg border p-4 ${LEVEL_STYLES[alert.level] || LEVEL_STYLES.INFO}`}
            >
              <div className="flex items-start justify-between">
                <div className="flex items-center gap-2">
                  <span className="rounded bg-black/20 px-1.5 py-0.5 text-xs font-bold">
                    {LEVEL_LABELS[alert.level]}
                  </span>
                  <span className="text-sm font-medium text-white">{alert.title}</span>
                </div>
                <span className="text-xs text-dashboard-muted">
                  {alert.agent_id}
                </span>
              </div>
              <p className="mt-1 text-xs text-dashboard-muted">{alert.description}</p>
              <span className="mt-2 block text-xs text-dashboard-muted">
                {new Date(alert.timestamp).toLocaleString()}
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
