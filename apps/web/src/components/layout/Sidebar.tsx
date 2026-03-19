interface Props {
  currentView: string;
  onNavigate: (view: "launch" | "grid" | "pipeline" | "messages" | "alerts") => void;
}

const LAUNCH_ITEM = { id: "launch" as const, label: "Iniciar", icon: "rocket" };

const NAV_ITEMS = [
  { id: "grid" as const, label: "Agent Grid", icon: "grid" },
  { id: "pipeline" as const, label: "Pipeline", icon: "flow" },
  { id: "messages" as const, label: "Messages", icon: "msg" },
  { id: "alerts" as const, label: "Alerts", icon: "bell" },
];

export default function Sidebar({ currentView, onNavigate }: Props) {
  return (
    <aside className="flex w-56 flex-col border-r border-dashboard-border bg-dashboard-card">
      <div className="p-4">
        <h1 className="text-lg font-bold text-white">Q-Agents</h1>
        <p className="text-xs text-dashboard-muted">Mission Control</p>
      </div>
      <nav className="flex-1 space-y-1 p-2">
        <button
          onClick={() => onNavigate(LAUNCH_ITEM.id)}
          className={`flex w-full items-center gap-2 rounded-lg px-3 py-2 text-left text-sm font-medium transition-colors ${
            currentView === LAUNCH_ITEM.id
              ? "bg-emerald-600/20 text-emerald-400"
              : "text-dashboard-muted hover:bg-dashboard-border hover:text-white"
          }`}
        >
          <svg className="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z" />
            <path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z" />
            <path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0" />
            <path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5" />
          </svg>
          {LAUNCH_ITEM.label}
        </button>
        <div className="my-2 border-t border-dashboard-border" />
        {NAV_ITEMS.map((item) => (
          <button
            key={item.id}
            onClick={() => onNavigate(item.id)}
            className={`w-full rounded-lg px-3 py-2 text-left text-sm transition-colors ${
              currentView === item.id
                ? "bg-blue-600/20 text-blue-400"
                : "text-dashboard-muted hover:bg-dashboard-border hover:text-white"
            }`}
          >
            {item.label}
          </button>
        ))}
      </nav>
      <div className="border-t border-dashboard-border p-4">
        <p className="text-xs text-dashboard-muted">27 Agents | 10 Layers</p>
      </div>
    </aside>
  );
}
