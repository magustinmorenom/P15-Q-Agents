interface Props {
  chart: string;
}

export default function MermaidRenderer({ chart }: Props) {
  // Simple code block renderer — in production, integrate with mermaid.js
  return (
    <pre className="overflow-auto rounded-lg bg-dashboard-bg p-4 text-xs text-dashboard-muted">
      <code>{chart}</code>
    </pre>
  );
}
