import { useCallback, useEffect, useRef, useState } from "react";
import type { ApprovalRequest, ChatMessage, PipelineSession } from "../../types/agent";
import {
  createPipelineSession,
  fetchChatMessages,
  fetchPipelineSession,
  pausePipeline,
  resumeFromCheckpoint,
  resumePipeline,
  sendChatMessage,
  startPipeline,
  stopPipeline,
  submitApproval,
  uploadMdFile,
} from "../../services/api";

const STORAGE_KEY = "q-agents-active-session";

interface Props {
  onPipelineChat: (handler: (sessionId: string, message: ChatMessage) => void) => void;
  onApprovalRequest: (handler: (request: ApprovalRequest) => void) => void;
  onPipelineReset?: () => void;
}

type Phase = "setup" | "ready" | "running" | "paused" | "completed" | "error" | "stopped";
type PipelineMode = "normal" | "dry_run" | "mock" | "gemini";

function phaseFromStatus(status: string): Phase {
  if (status === "running") return "running";
  if (status === "paused") return "paused";
  if (status === "completed") return "completed";
  if (status === "stopped") return "stopped";
  if (status === "error") return "error";
  if (status === "ready") return "ready";
  return "setup";
}

const MODE_LABELS: Record<PipelineMode, string> = {
  normal: "Normal",
  dry_run: "Dry-Run (LLM barato)",
  mock: "Mock (sin LLM)",
  gemini: "Gemini Flash",
};

const MODE_BADGES: Record<PipelineMode, string> = {
  normal: "bg-blue-500/20 text-blue-400",
  dry_run: "bg-yellow-500/20 text-yellow-400",
  mock: "bg-purple-500/20 text-purple-400",
  gemini: "bg-green-500/20 text-green-400",
};

export default function PipelineChat({ onPipelineChat, onApprovalRequest, onPipelineReset }: Props) {
  const [phase, setPhase] = useState<Phase>("setup");
  const [session, setSession] = useState<PipelineSession | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [setupCollapsed, setSetupCollapsed] = useState(false);
  const [loading, setLoading] = useState(false);
  const [restoring, setRestoring] = useState(true);
  const [pipelineMode, setPipelineMode] = useState<PipelineMode>("normal");

  // Approval gate state
  const [pendingGate, setPendingGate] = useState<ApprovalRequest | null>(null);
  const [approvalComment, setApprovalComment] = useState("");
  const [approvalLoading, setApprovalLoading] = useState(false);

  // Setup form
  const [projectName, setProjectName] = useState("");
  const [rootFolder, setRootFolder] = useState("");
  const [permBash, setPermBash] = useState(true);
  const [permFs, setPermFs] = useState(true);

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  // ── Restore session on mount ──
  useEffect(() => {
    const savedId = localStorage.getItem(STORAGE_KEY);
    if (!savedId) {
      setRestoring(false);
      return;
    }
    (async () => {
      try {
        const s = await fetchPipelineSession(savedId);
        setSession(s);
        setPhase(phaseFromStatus(s.status));
        if (s.pipeline_mode) setPipelineMode(s.pipeline_mode as PipelineMode);
        if (s.status !== "setup") setSetupCollapsed(true);
        const msgs = await fetchChatMessages(s.session_id);
        setMessages(msgs);
      } catch {
        localStorage.removeItem(STORAGE_KEY);
      } finally {
        setRestoring(false);
      }
    })();
  }, []);

  // Poll for new messages when pipeline is running or paused (backup for WS)
  useEffect(() => {
    if ((phase !== "running" && phase !== "paused") || !session) return;
    const interval = setInterval(async () => {
      try {
        const msgs = await fetchChatMessages(session.session_id);
        setMessages((prev) => {
          const byId = new Map(msgs.map((m) => [m.id, m]));
          for (const m of prev) {
            if (!byId.has(m.id)) byId.set(m.id, m);
          }
          return Array.from(byId.values()).sort((a, b) => a.id - b.id);
        });
        const s = await fetchPipelineSession(session.session_id);
        if (s.status !== session.status) {
          setSession(s);
          setPhase(phaseFromStatus(s.status));
        }
      } catch (err) {
        if (err instanceof Error && err.message.includes("404")) {
          localStorage.removeItem(STORAGE_KEY);
          setSession(null);
          setMessages([]);
          setPhase("setup");
          setSetupCollapsed(false);
        }
      }
    }, 3000);
    return () => clearInterval(interval);
  }, [phase, session]);

  // Auto-scroll on new messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, pendingGate]);

  // Register WS handler for chat
  const handleWsMessage = useCallback(
    (sessionId: string, message: ChatMessage) => {
      if (session && sessionId === session.session_id) {
        setMessages((prev) => {
          if (prev.some((m) => m.id === message.id)) return prev;
          return [...prev, message];
        });
      }
    },
    [session],
  );

  useEffect(() => {
    onPipelineChat(handleWsMessage);
  }, [onPipelineChat, handleWsMessage]);

  // Register WS handler for approval requests
  const handleApprovalRequest = useCallback(
    (request: ApprovalRequest) => {
      if (session && request.session_id === session.session_id) {
        setPendingGate(request);
      }
    },
    [session],
  );

  useEffect(() => {
    onApprovalRequest(handleApprovalRequest);
  }, [onApprovalRequest, handleApprovalRequest]);

  // ── Actions ──

  const handlePickFolder = async () => {
    try {
      if ("showDirectoryPicker" in window) {
        const dirHandle = await (window as unknown as { showDirectoryPicker: () => Promise<FileSystemDirectoryHandle> }).showDirectoryPicker();
        setRootFolder(dirHandle.name);
      } else {
        const path = prompt("Ingrese la ruta de la carpeta del proyecto:");
        if (path) setRootFolder(path);
      }
    } catch (err) {
      if ((err as Error).name !== "AbortError") console.error("Error picking folder:", err);
    }
  };

  const handleCreateSession = async () => {
    if (!projectName.trim() || !rootFolder.trim()) return;
    setLoading(true);
    try {
      const s = await createPipelineSession({
        project_name: projectName.trim(),
        root_folder: rootFolder.trim(),
        permissions: { bash: permBash, filesystem: permFs },
      });
      setSession(s);
      localStorage.setItem(STORAGE_KEY, s.session_id);
      const msgs = await fetchChatMessages(s.session_id);
      setMessages(msgs);
      setPhase("ready");
    } catch (err) {
      console.error("Error creating session:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleSend = async () => {
    if (!input.trim() || !session) return;
    const text = input.trim();
    setInput("");
    try {
      const msg = await sendChatMessage(session.session_id, { content: text });
      setMessages((prev) => [...prev, msg]);
    } catch (err) {
      console.error("Error sending message:", err);
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file || !session) return;
    try {
      const msg = await uploadMdFile(session.session_id, file);
      setMessages((prev) => [...prev, msg]);
    } catch (err) {
      console.error("Error uploading file:", err);
    }
    if (fileInputRef.current) fileInputRef.current.value = "";
  };

  const handleStart = async () => {
    if (!session) return;
    setLoading(true);
    try {
      onPipelineReset?.();
      const updated = await startPipeline(session.session_id, pipelineMode);
      setSession(updated);
      setPhase("running");
      setSetupCollapsed(true);
      const msgs = await fetchChatMessages(session.session_id);
      setMessages(msgs);
    } catch (err) {
      console.error("Error starting pipeline:", err);
    } finally {
      setLoading(false);
    }
  };

  const handlePause = async () => {
    if (!session) return;
    setLoading(true);
    try {
      const updated = await pausePipeline(session.session_id);
      setSession(updated);
      setPhase("paused");
    } catch (err) {
      console.error("Error pausing pipeline:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleResume = async () => {
    if (!session) return;
    setLoading(true);
    try {
      const updated = await resumePipeline(session.session_id);
      setSession(updated);
      setPhase("running");
    } catch (err) {
      console.error("Error resuming pipeline:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleResumeCheckpoint = async () => {
    if (!session) return;
    setLoading(true);
    try {
      onPipelineReset?.();
      const updated = await resumeFromCheckpoint(session.session_id);
      setSession(updated);
      setPhase("running");
    } catch (err) {
      console.error("Error resuming from checkpoint:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleStop = async () => {
    if (!session) return;
    setLoading(true);
    try {
      await stopPipeline(session.session_id);
    } catch (err) {
      console.error("Error stopping pipeline:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleApprovalDecision = async (decision: "approved" | "rejected" | "modified") => {
    if (!session || !pendingGate) return;
    setApprovalLoading(true);
    try {
      await submitApproval(session.session_id, pendingGate.gate_id, decision, approvalComment || undefined);
      setPendingGate(null);
      setApprovalComment("");
    } catch (err) {
      console.error("Error submitting approval:", err);
    } finally {
      setApprovalLoading(false);
    }
  };

  const handleNewSession = () => {
    localStorage.removeItem(STORAGE_KEY);
    setSession(null);
    setMessages([]);
    setPhase("setup");
    setSetupCollapsed(false);
    setProjectName("");
    setRootFolder("");
    setPendingGate(null);
    setPipelineMode("normal");
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  // ── Rendering helpers ──

  const roleColor = (role: string) => {
    switch (role) {
      case "user": return "text-blue-400";
      case "agent": return "text-emerald-400";
      case "system": return "text-gray-400";
      default: return "text-dashboard-muted";
    }
  };

  const roleBg = (role: string) => {
    switch (role) {
      case "user": return "bg-blue-500/10 border-blue-500/20";
      case "agent": return "bg-emerald-500/10 border-emerald-500/20";
      case "system": return "bg-gray-500/10 border-gray-500/20";
      default: return "bg-dashboard-card";
    }
  };

  const roleLabel = (msg: ChatMessage) => {
    if (msg.role === "agent" && msg.agent_id) return msg.agent_id;
    if (msg.role === "user") return "Tu";
    return "Sistema";
  };

  const activeModeLabel = session?.pipeline_mode || pipelineMode;

  const phaseBadge = () => {
    const styles: Record<Phase, string> = {
      running: "bg-emerald-500/20 text-emerald-400",
      paused: "bg-yellow-500/20 text-yellow-400",
      ready: "bg-yellow-500/20 text-yellow-400",
      completed: "bg-blue-500/20 text-blue-400",
      error: "bg-red-500/20 text-red-400",
      stopped: "bg-orange-500/20 text-orange-400",
      setup: "bg-gray-500/20 text-gray-400",
    };
    const labels: Record<Phase, string> = {
      running: "En ejecucion",
      paused: "Pausado",
      ready: "Listo",
      completed: "Completado",
      error: "Error",
      stopped: "Detenido",
      setup: "Configurando",
    };
    return (
      <span className={`rounded-full px-3 py-1 text-xs font-medium ${styles[phase]}`}>
        {labels[phase]}
      </span>
    );
  };

  const isTerminal = phase === "completed" || phase === "error" || phase === "stopped";

  if (restoring) {
    return (
      <div className="flex h-full items-center justify-center">
        <p className="text-sm text-dashboard-muted">Cargando sesion...</p>
      </div>
    );
  }

  return (
    <div className="flex h-full flex-col">
      <div className="mb-4 flex items-center justify-between">
        <h2 className="text-xl font-bold text-white">Iniciar Pipeline</h2>
        <div className="flex items-center gap-2">
          {/* Mode badge */}
          {session && phase !== "setup" && activeModeLabel !== "normal" && (
            <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${MODE_BADGES[activeModeLabel as PipelineMode] || ""}`}>
              {MODE_LABELS[activeModeLabel as PipelineMode] || activeModeLabel}
            </span>
          )}

          {session && phaseBadge()}

          {/* Pipeline controls */}
          {phase === "running" && (
            <>
              <button
                onClick={handlePause}
                disabled={loading}
                className="rounded-md bg-yellow-600 px-3 py-1.5 text-xs font-medium text-white transition-colors hover:bg-yellow-700 disabled:opacity-50"
                title="Pausar pipeline"
              >
                <svg className="inline-block h-3.5 w-3.5" viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="4" width="4" height="16" rx="1" /><rect x="14" y="4" width="4" height="16" rx="1" /></svg>
                <span className="ml-1.5">Pausar</span>
              </button>
              <button
                onClick={handleStop}
                disabled={loading}
                className="rounded-md bg-red-600 px-3 py-1.5 text-xs font-medium text-white transition-colors hover:bg-red-700 disabled:opacity-50"
                title="Detener pipeline"
              >
                <svg className="inline-block h-3.5 w-3.5" viewBox="0 0 24 24" fill="currentColor"><rect x="5" y="5" width="14" height="14" rx="2" /></svg>
                <span className="ml-1.5">Detener</span>
              </button>
            </>
          )}

          {phase === "paused" && (
            <>
              <button
                onClick={handleResume}
                disabled={loading}
                className="rounded-md bg-emerald-600 px-3 py-1.5 text-xs font-medium text-white transition-colors hover:bg-emerald-700 disabled:opacity-50"
                title="Reanudar pipeline"
              >
                <svg className="inline-block h-3.5 w-3.5" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z" /></svg>
                <span className="ml-1.5">Reanudar</span>
              </button>
              <button
                onClick={handleStop}
                disabled={loading}
                className="rounded-md bg-red-600 px-3 py-1.5 text-xs font-medium text-white transition-colors hover:bg-red-700 disabled:opacity-50"
                title="Detener pipeline"
              >
                <svg className="inline-block h-3.5 w-3.5" viewBox="0 0 24 24" fill="currentColor"><rect x="5" y="5" width="14" height="14" rx="2" /></svg>
                <span className="ml-1.5">Detener</span>
              </button>
            </>
          )}

          {isTerminal && (
            <div className="flex gap-1">
              {(phase === "error" || phase === "stopped") && (
                <button
                  onClick={handleResumeCheckpoint}
                  disabled={loading}
                  className="rounded-md bg-amber-600 px-3 py-1.5 text-xs font-medium text-white transition-colors hover:bg-amber-700 disabled:opacity-50"
                  title="Reanudar desde ultimo checkpoint"
                >
                  <svg className="inline-block h-3.5 w-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8" /><path d="M3 3v5h5" /></svg>
                  <span className="ml-1.5">Desde Checkpoint</span>
                </button>
              )}
              <button
                onClick={handleNewSession}
                className="rounded-md bg-blue-600 px-3 py-1.5 text-xs font-medium text-white transition-colors hover:bg-blue-700"
                title="Nuevo proyecto"
              >
                <svg className="inline-block h-3.5 w-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M12 5v14m-7-7h14" /></svg>
                <span className="ml-1.5">Nuevo Proyecto</span>
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Setup section */}
      {phase === "setup" ? (
        <div className="mb-4 rounded-lg border border-dashboard-border bg-dashboard-card p-4">
          <h3 className="mb-3 text-sm font-semibold text-white">Configuracion del Proyecto</h3>
          <div className="space-y-3">
            <div>
              <label className="mb-1 block text-xs text-dashboard-muted">Nombre del Proyecto</label>
              <input
                type="text"
                value={projectName}
                onChange={(e) => setProjectName(e.target.value)}
                placeholder="Mi proyecto..."
                className="w-full rounded-md border border-dashboard-border bg-dashboard-bg px-3 py-2 text-sm text-white placeholder-dashboard-muted focus:border-blue-500 focus:outline-none"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs text-dashboard-muted">Carpeta Raiz</label>
              <div className="flex gap-2">
                <input
                  type="text"
                  value={rootFolder}
                  onChange={(e) => setRootFolder(e.target.value)}
                  placeholder="/ruta/al/proyecto"
                  className="flex-1 rounded-md border border-dashboard-border bg-dashboard-bg px-3 py-2 text-sm text-white placeholder-dashboard-muted focus:border-blue-500 focus:outline-none"
                />
                <button
                  type="button"
                  onClick={handlePickFolder}
                  className="rounded-md border border-dashboard-border px-3 py-2 text-sm text-dashboard-muted transition-colors hover:bg-dashboard-border hover:text-white"
                >
                  Examinar
                </button>
              </div>
            </div>
            <div className="flex gap-4">
              <label className="flex items-center gap-2 text-sm text-dashboard-muted">
                <input type="checkbox" checked={permBash} onChange={(e) => setPermBash(e.target.checked)} className="rounded border-dashboard-border" />
                Bash
              </label>
              <label className="flex items-center gap-2 text-sm text-dashboard-muted">
                <input type="checkbox" checked={permFs} onChange={(e) => setPermFs(e.target.checked)} className="rounded border-dashboard-border" />
                Filesystem
              </label>
            </div>
            <button
              onClick={handleCreateSession}
              disabled={!projectName.trim() || !rootFolder.trim() || loading}
              className="w-full rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {loading ? "Creando..." : "Crear Sesion"}
            </button>
          </div>
        </div>
      ) : (
        <div
          className="mb-4 cursor-pointer rounded-lg border border-dashboard-border bg-dashboard-card p-3"
          onClick={() => setSetupCollapsed(!setupCollapsed)}
        >
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <span className="text-sm font-medium text-white">{session?.project_name}</span>
              <span className="text-xs text-dashboard-muted">{session?.root_folder}</span>
            </div>
            <svg
              className={`h-4 w-4 text-dashboard-muted transition-transform ${setupCollapsed ? "" : "rotate-180"}`}
              viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"
            >
              <path d="m6 9 6 6 6-6" />
            </svg>
          </div>
          {!setupCollapsed && (
            <div className="mt-2 text-xs text-dashboard-muted">
              Permisos: {session?.permissions.bash ? "Bash " : ""}{session?.permissions.filesystem ? "Filesystem" : ""}
            </div>
          )}
        </div>
      )}

      {/* Chat area */}
      {session && (
        <div className="flex min-h-0 flex-1 flex-col rounded-lg border border-dashboard-border bg-dashboard-card">
          <div className="flex-1 space-y-2 overflow-y-auto p-4">
            {messages.map((msg) => (
              <div key={msg.id} className={`rounded-md border p-3 ${roleBg(msg.role)}`}>
                <div className="mb-1 flex items-center gap-2">
                  <span className={`text-xs font-semibold ${roleColor(msg.role)}`}>{roleLabel(msg)}</span>
                  <span className="text-xs text-dashboard-muted">{new Date(msg.created_at).toLocaleTimeString()}</span>
                </div>
                <p className="whitespace-pre-wrap text-sm text-white">{msg.content}</p>
                {msg.attachment_filename && (
                  <div className="mt-2 flex items-center gap-1 rounded bg-dashboard-bg px-2 py-1 text-xs text-dashboard-muted">
                    <svg className="h-3 w-3" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="m21.44 11.05-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48" />
                    </svg>
                    {msg.attachment_filename}
                  </div>
                )}
              </div>
            ))}

            {/* Approval gate card */}
            {pendingGate && (
              <div className="rounded-md border border-amber-500/30 bg-amber-500/10 p-4">
                <div className="mb-2 flex items-center gap-2">
                  <svg className="h-5 w-5 text-amber-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M12 9v4m0 4h.01M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0Z" />
                  </svg>
                  <span className="text-sm font-semibold text-amber-400">
                    {pendingGate.gate_type === "analyst_question" ? "Pregunta del Analista" :
                     pendingGate.gate_type === "file_review" ? "Revision de Archivos" :
                     "Aprobacion Requerida"}
                  </span>
                  <span className="rounded-full bg-amber-500/20 px-2 py-0.5 text-xs text-amber-400">
                    {pendingGate.phase_name}
                  </span>
                </div>
                <p className="mb-3 text-sm text-white">{pendingGate.description}</p>

                {/* Show context (agents, files, etc.) */}
                {Array.isArray(pendingGate.context?.agents) && (
                  <div className="mb-3 flex flex-wrap gap-1">
                    {(pendingGate.context.agents as string[]).map((aid: string) => (
                      <span key={aid} className="rounded bg-dashboard-bg px-2 py-0.5 font-mono text-xs text-dashboard-muted">{aid}</span>
                    ))}
                  </div>
                )}

                {/* File review list */}
                {Array.isArray(pendingGate.context?.files) && (
                  <div className="mb-3 max-h-40 space-y-1 overflow-y-auto">
                    {(pendingGate.context.files as { path: string; size: number; preview: string }[]).map((f: { path: string; size: number; preview: string }) => (
                      <details key={f.path} className="rounded bg-dashboard-bg">
                        <summary className="cursor-pointer px-2 py-1 text-xs text-white hover:bg-dashboard-border">
                          {f.path} <span className="text-dashboard-muted">({f.size} chars)</span>
                        </summary>
                        <pre className="max-h-32 overflow-auto p-2 text-xs text-dashboard-muted">{f.preview}</pre>
                      </details>
                    ))}
                  </div>
                )}

                <textarea
                  value={approvalComment}
                  onChange={(e) => setApprovalComment(e.target.value)}
                  placeholder={
                    pendingGate.gate_type === "analyst_question"
                      ? "Escriba su respuesta..."
                      : "Comentario opcional..."
                  }
                  className="mb-3 w-full rounded-md border border-dashboard-border bg-dashboard-bg px-3 py-2 text-sm text-white placeholder-dashboard-muted focus:border-amber-500 focus:outline-none"
                  rows={2}
                />
                <div className="flex gap-2">
                  <button
                    onClick={() => handleApprovalDecision("approved")}
                    disabled={approvalLoading}
                    className="rounded-md bg-emerald-600 px-4 py-1.5 text-xs font-medium text-white transition-colors hover:bg-emerald-700 disabled:opacity-50"
                  >
                    {pendingGate.gate_type === "analyst_question" ? "Responder" : "Aprobar"}
                  </button>
                  {pendingGate.gate_type !== "analyst_question" && (
                    <>
                      <button
                        onClick={() => handleApprovalDecision("rejected")}
                        disabled={approvalLoading}
                        className="rounded-md bg-red-600 px-4 py-1.5 text-xs font-medium text-white transition-colors hover:bg-red-700 disabled:opacity-50"
                      >
                        Rechazar
                      </button>
                      <button
                        onClick={() => handleApprovalDecision("modified")}
                        disabled={approvalLoading || !approvalComment.trim()}
                        className="rounded-md bg-amber-600 px-4 py-1.5 text-xs font-medium text-white transition-colors hover:bg-amber-700 disabled:opacity-50"
                      >
                        Sugerir Cambios
                      </button>
                    </>
                  )}
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* Input + action bar */}
          <div className="border-t border-dashboard-border p-3">
            <div className="flex gap-2">
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Escriba un mensaje..."
                className="flex-1 rounded-md border border-dashboard-border bg-dashboard-bg px-3 py-2 text-sm text-white placeholder-dashboard-muted focus:border-blue-500 focus:outline-none"
              />
              <input ref={fileInputRef} type="file" accept=".md" onChange={handleFileUpload} className="hidden" />
              <button
                onClick={() => fileInputRef.current?.click()}
                className="rounded-md border border-dashboard-border px-3 py-2 text-dashboard-muted transition-colors hover:bg-dashboard-border hover:text-white"
                title="Adjuntar .md"
              >
                <svg className="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="m21.44 11.05-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48" />
                </svg>
              </button>
              <button
                onClick={handleSend}
                disabled={!input.trim()}
                className="rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
              >
                Enviar
              </button>
            </div>

            {/* Start button with mode selector */}
            {phase === "ready" && (
              <div className="mt-2 flex gap-2">
                <select
                  value={pipelineMode}
                  onChange={(e) => setPipelineMode(e.target.value as PipelineMode)}
                  className="rounded-md border border-dashboard-border bg-dashboard-bg px-3 py-2 text-sm text-white focus:border-blue-500 focus:outline-none"
                >
                  <option value="normal">Normal</option>
                  <option value="dry_run">Dry-Run (LLM barato)</option>
                  <option value="mock">Mock (sin LLM)</option>
                  <option value="gemini">Gemini Flash</option>
                </select>
                <button
                  onClick={handleStart}
                  disabled={loading}
                  className="flex-1 rounded-md bg-emerald-600 px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-emerald-700 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  <svg className="mr-2 inline-block h-4 w-4" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z" /></svg>
                  {loading ? "Iniciando..." : `Iniciar Pipeline (${MODE_LABELS[pipelineMode]})`}
                </button>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
