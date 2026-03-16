import { useEffect, useState } from "react";
import AgentGrid from "./components/dashboard/AgentGrid";
import AlertPanel from "./components/dashboard/AlertPanel";
import MessageTrace from "./components/dashboard/MessageTrace";
import PipelineView from "./components/dashboard/PipelineView";
import Header from "./components/layout/Header";
import MainLayout from "./components/layout/MainLayout";
import Sidebar from "./components/layout/Sidebar";
import { useWebSocket } from "./hooks/useWebSocket";
import type { Agent } from "./types/agent";
import { fetchAgents } from "./services/api";

type View = "grid" | "pipeline" | "messages" | "alerts";

export default function App() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [currentView, setCurrentView] = useState<View>("grid");
  const { alerts, messages } = useWebSocket();

  useEffect(() => {
    fetchAgents().then(setAgents).catch(console.error);
    const interval = setInterval(() => {
      fetchAgents().then(setAgents).catch(console.error);
    }, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <MainLayout
      sidebar={<Sidebar currentView={currentView} onNavigate={setCurrentView} />}
      header={<Header agentCount={agents.length} activeCount={agents.filter((a) => a.status === "ACTIVE").length} />}
    >
      {currentView === "grid" && <AgentGrid agents={agents} />}
      {currentView === "pipeline" && <PipelineView agents={agents} />}
      {currentView === "messages" && <MessageTrace messages={messages} />}
      {currentView === "alerts" && <AlertPanel alerts={alerts} />}
    </MainLayout>
  );
}
