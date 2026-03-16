import type { ReactNode } from "react";

interface Props {
  sidebar: ReactNode;
  header: ReactNode;
  children: ReactNode;
}

export default function MainLayout({ sidebar, header, children }: Props) {
  return (
    <div className="flex h-screen bg-dashboard-bg">
      {sidebar}
      <div className="flex flex-1 flex-col overflow-hidden">
        {header}
        <main className="flex-1 overflow-auto p-6">{children}</main>
      </div>
    </div>
  );
}
