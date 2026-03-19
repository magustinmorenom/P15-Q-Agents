import { useCallback, useEffect, useRef, useState } from "react";
import type { ChatMessage, PipelineSession } from "../../types/agent";
import {
  createPipelineSession,
  fetchChatMessages,
  fetchPipelineSession,
  pausePipeline,
  resumePipeline,
  sendChatMessage,
  startPipeline,
  stopPipeline,
  uploadMdFile,
} from "../../services/api";

const STORAGE_KEY = "q-agents-active-session";

interface Props {
  onPipelineChat: (handler: (sessionId: string, message: ChatMessage) => void) => void;
}

type Phase = "setup" | "ready" | "running" | "paused" | "completed" | "error" | "stopped";

function phaseFromStatus(status: string): Phase {
  if (status === "running") return "running";
  if (status === "paused") return "paused";
  if (status === "completed") return "completed";
  if (status === "stopped") return "stopped";
  if (status === "error") return "error";
  if (status === "ready") return "ready";
  return "setup";
}

export default function PipelineChat({ onPipelineChat }: Props) {
  const [phase, setPhase] = useState<Phase>("setup");
  const [session, setSession] = useState<PipelineSession | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [setupCollapsed, setSetupCollapsed] = useState(false);
  const [loading, setLoading] = useState(false);
  const [restoring, setRestoring] = useState(true);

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
        // Session deleted (e.g., after --clean reboot) → reset to setup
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
  }, [messages]);

  // Register WS handler
  const handleWsMessage = useCallback(
    (sessionId: string, message: ChatMessage) => {
      if (session && sessionId === session.session_id) {
        setMessages((prev) => {
          if (prev.some((m) => m.id === message.id)) return prev;
          return [...prev, message];
        });
        // Sync phase from WS messages (e.g. "Pipeline pausado", "Pipeline detenido")
      }
    },
    [session],
  );

  useEffect(() => {
    onPipelineChat(handleWsMessage);
  }, [onPipelineChat, handleWsMessage]);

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
      const updated = await startPipeline(session.session_id);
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

  const handleStop = async () => {
    if (!session) return;
    setLoading(true);
    try {
      await stopPipeline(session.session_id);
      // Status will be updated via polling/WS when the pipeline actually stops
    } catch (err) {
      console.error("Error stopping pipeline:", err);
    } finally {
      setLoading(false);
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
            <button
              onClick={handleNewSession}
              className="rounded-md bg-blue-600 px-3 py-1.5 text-xs font-medium text-white transition-colors hover:bg-blue-700"
              title="Nuevo proyecto"
            >
              <svg className="inline-block h-3.5 w-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M12 5v14m-7-7h14" /></svg>
              <span className="ml-1.5">Nuevo Proyecto</span>
            </button>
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
            {phase === "ready" && (
              <button
                onClick={handleStart}
                disabled={loading}
                className="mt-2 w-full rounded-md bg-emerald-600 px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-emerald-700 disabled:cursor-not-allowed disabled:opacity-50"
              >
                <svg className="mr-2 inline-block h-4 w-4" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z" /></svg>
                {loading ? "Iniciando..." : "Iniciar Pipeline"}
              </button>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
