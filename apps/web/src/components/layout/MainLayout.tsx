import type { ReactNode } from "react";

interface Props {
  sidebar: ReactNode;
  header: ReactNode;
  children: ReactNode;
  secondaryPanel?: ReactNode;
}

export default function MainLayout({ sidebar, header, children, secondaryPanel }: Props) {
  return (
    <div className="flex h-screen bg-dashboard-bg">
      {sidebar}
      <div className="flex flex-1 flex-col overflow-hidden">
        {header}
        {secondaryPanel ? (
          <div className="flex flex-1 overflow-hidden">
            <main className="flex w-1/2 flex-col overflow-auto border-r border-dashboard-border p-6">
              {children}
            </main>
            <aside className="flex w-1/2 flex-col overflow-auto p-6">
              {secondaryPanel}
            </aside>
          </div>
        ) : (
          <main className="flex-1 overflow-auto p-6">{children}</main>
        )}
      </div>
    </div>
  );
}
