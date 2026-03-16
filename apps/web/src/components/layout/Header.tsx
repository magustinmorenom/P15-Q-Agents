interface Props {
  agentCount: number;
  activeCount: number;
}

export default function Header({ agentCount, activeCount }: Props) {
  return (
    <header className="flex items-center justify-between border-b border-dashboard-border bg-dashboard-card px-6 py-3">
      <div className="flex items-center gap-4">
        <div className="flex items-center gap-2">
          <div className="h-2 w-2 rounded-full bg-green-500 animate-pulse" />
          <span className="text-sm text-dashboard-text">System Online</span>
        </div>
        <span className="text-sm text-dashboard-muted">
          {activeCount} active / {agentCount} total
        </span>
      </div>
      <div className="flex items-center gap-3">
        <span className="text-xs text-dashboard-muted">
          {new Date().toLocaleTimeString()}
        </span>
      </div>
    </header>
  );
}
