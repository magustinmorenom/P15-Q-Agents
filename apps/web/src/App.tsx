import { useCallback, useEffect, useState } from "react";
import AgentActivityPanel from "./components/dashboard/AgentActivityPanel";
import AgentDetailPanel from "./components/dashboard/AgentDetailPanel";
import AgentGrid from "./components/dashboard/AgentGrid";
import AlertPanel from "./components/dashboard/AlertPanel";
import MessageTrace from "./components/dashboard/MessageTrace";
import PipelineChat from "./components/dashboard/PipelineChat";
import PipelineView from "./components/dashboard/PipelineView";
import Header from "./components/layout/Header";
import MainLayout from "./components/layout/MainLayout";
import Sidebar from "./components/layout/Sidebar";
import { useWebSocket } from "./hooks/useWebSocket";
import type { Agent, AgentDetailEvent, AgentLog } from "./types/agent";
import { fetchAgents } from "./services/api";

type View = "launch" | "grid" | "pipeline" | "messages" | "alerts";

export default function App() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [agentLogs, setAgentLogs] = useState<AgentLog[]>([]);
  const [currentView, setCurrentView] = useState<View>("launch");
  const [selectedAgentId, setSelectedAgentId] = useState<string | null>(null);
  const [agentDetailEvents, setAgentDetailEvents] = useState<AgentDetailEvent[]>([]);
  const { alerts, messages, onPipelineChat, onAgentUpdate, onAgentLog, onAgentDetail, onApprovalRequest } = useWebSocket();
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null);

  useEffect(() => {
    fetchAgents().then(setAgents).catch(console.error);
    const interval = setInterval(() => {
      fetchAgents().then(setAgents).catch(console.error);
    }, 5000);
    return () => clearInterval(interval);
  }, []);

  // Real-time agent updates via WS
  const handleAgentUpdate = useCallback(
    (update: { agent_id: string; status: string; task: string | null }) => {
      setAgents((prev) =>
        prev.map((a) =>
          a.agent_id === update.agent_id
            ? { ...a, status: update.status as Agent["status"], current_task: update.task }
            : a
        )
      );
    },
    [],
  );

  // Track active session from localStorage (set by PipelineChat)
  useEffect(() => {
    const check = () => setActiveSessionId(localStorage.getItem("q-agents-active-session"));
    check();
    const interval = setInterval(check, 2000);
    return () => clearInterval(interval);
  }, []);

  // Called by PipelineChat when pipeline starts or resumes — clears stale state
  const handlePipelineReset = useCallback(() => {
    setAgentDetailEvents([]);
    setAgentLogs([]);
    setSelectedAgentId(null);
  }, []);

  // Real-time agent log events via WS
  const handleAgentLog = useCallback((log: AgentLog) => {
    setAgentLogs((prev) => [...prev, log].slice(-500));
  }, []);

  // Real-time agent detail events via WS
  const handleAgentDetail = useCallback((event: AgentDetailEvent) => {
    setAgentDetailEvents((prev) => [...prev, event].slice(-500));
  }, []);

  // Agent click handler — toggle selection, clear events on change
  const handleAgentClick = useCallback((agentId: string) => {
    setSelectedAgentId((prev) => {
      if (prev === agentId) return null;
      return agentId;
    });
  }, []);

  useEffect(() => {
    onAgentUpdate(handleAgentUpdate);
  }, [onAgentUpdate, handleAgentUpdate]);

  useEffect(() => {
    onAgentLog(handleAgentLog);
  }, [onAgentLog, handleAgentLog]);

  useEffect(() => {
    onAgentDetail(handleAgentDetail);
  }, [onAgentDetail, handleAgentDetail]);

  const isLaunch = currentView === "launch";
  const showGrid = currentView === "grid";
  const showPipeline = currentView === "pipeline";

  // Determine secondary panel
  const selectedAgent = selectedAgentId ? agents.find((a) => a.agent_id === selectedAgentId) : null;
  const filteredEvents = selectedAgentId
    ? agentDetailEvents.filter((e) => e.agent_id === selectedAgentId)
    : [];

  let secondaryPanel: React.ReactNode | undefined;
  if (isLaunch) {
    secondaryPanel = <AgentActivityPanel agents={agents} agentLogs={agentLogs} sessionId={activeSessionId} />;
  } else if ((showGrid || showPipeline) && selectedAgent) {
    secondaryPanel = (
      <AgentDetailPanel
        agent={selectedAgent}
        events={filteredEvents}
        onClose={() => setSelectedAgentId(null)}
      />
    );
  }

  return (
    <MainLayout
      sidebar={<Sidebar currentView={currentView} onNavigate={setCurrentView} />}
      header={<Header agentCount={agents.length} activeCount={agents.filter((a) => a.status === "ACTIVE").length} />}
      secondaryPanel={secondaryPanel}
    >
      {/* PipelineChat always mounted — preserves state across navigation */}
      <div className={isLaunch ? "flex h-full flex-col" : "hidden"}>
        <PipelineChat onPipelineChat={onPipelineChat} onApprovalRequest={onApprovalRequest} onPipelineReset={handlePipelineReset} />
      </div>
      {showGrid && <AgentGrid agents={agents} onAgentClick={handleAgentClick} selectedAgentId={selectedAgentId} />}
      {showPipeline && <PipelineView agents={agents} onAgentClick={handleAgentClick} selectedAgentId={selectedAgentId} />}
      {currentView === "messages" && <MessageTrace messages={messages} />}
      {currentView === "alerts" && <AlertPanel alerts={alerts} />}
    </MainLayout>
  );
}
