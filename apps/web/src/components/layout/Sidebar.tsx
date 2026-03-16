interface Props {
  currentView: string;
  onNavigate: (view: "grid" | "pipeline" | "messages" | "alerts") => void;
}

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
