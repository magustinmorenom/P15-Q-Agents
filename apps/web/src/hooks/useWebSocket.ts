import { useEffect, useRef, useState, useCallback } from "react";
import type { AgentDetailEvent, AgentLog, Alert, ApprovalRequest, ChatMessage, MessageTraceItem } from "../types/agent";
import { createWebSocket, type WSMessage, type WebSocketHandle } from "../services/websocket";

type PipelineChatHandler = (sessionId: string, message: ChatMessage) => void;
type AgentUpdateHandler = (update: { agent_id: string; status: string; task: string | null }) => void;
type AgentLogHandler = (log: AgentLog) => void;
type AgentDetailHandler = (event: AgentDetailEvent) => void;
type ApprovalRequestHandler = (request: ApprovalRequest) => void;

export function useWebSocket() {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [messages, setMessages] = useState<MessageTraceItem[]>([]);
  const wsRef = useRef<WebSocketHandle | null>(null);
  const pipelineChatHandlerRef = useRef<PipelineChatHandler | null>(null);
  const agentUpdateHandlerRef = useRef<AgentUpdateHandler | null>(null);
  const agentLogHandlerRef = useRef<AgentLogHandler | null>(null);
  const agentDetailHandlerRef = useRef<AgentDetailHandler | null>(null);
  const approvalRequestHandlerRef = useRef<ApprovalRequestHandler | null>(null);

  const onPipelineChat = useCallback((handler: PipelineChatHandler) => {
    pipelineChatHandlerRef.current = handler;
  }, []);

  const onAgentUpdate = useCallback((handler: AgentUpdateHandler) => {
    agentUpdateHandlerRef.current = handler;
  }, []);

  const onAgentLog = useCallback((handler: AgentLogHandler) => {
    agentLogHandlerRef.current = handler;
  }, []);

  const onAgentDetail = useCallback((handler: AgentDetailHandler) => {
    agentDetailHandlerRef.current = handler;
  }, []);

  const onApprovalRequest = useCallback((handler: ApprovalRequestHandler) => {
    approvalRequestHandlerRef.current = handler;
  }, []);

  useEffect(() => {
    const handleMessage = (msg: WSMessage) => {
      switch (msg.type) {
        case "alert":
          setAlerts((prev) => [msg.data as unknown as Alert, ...prev].slice(0, 100));
          break;
        case "message_trace":
          setMessages((prev) => [msg.data as unknown as MessageTraceItem, ...prev].slice(0, 200));
          break;
        case "pipeline_chat": {
          const data = msg.data as { session_id: string; message: ChatMessage };
          pipelineChatHandlerRef.current?.(data.session_id, data.message);
          break;
        }
        case "agent_update": {
          const data = msg.data as { agent_id: string; status: string; task: string | null };
          agentUpdateHandlerRef.current?.(data);
          break;
        }
        case "agent_log": {
          const data = msg.data as unknown as AgentLog;
          agentLogHandlerRef.current?.(data);
          break;
        }
        case "agent_detail": {
          const data = msg.data as unknown as AgentDetailEvent;
          agentDetailHandlerRef.current?.(data);
          break;
        }
        case "approval_request": {
          const data = msg.data as unknown as ApprovalRequest;
          approvalRequestHandlerRef.current?.(data);
          break;
        }
      }
    };

    wsRef.current = createWebSocket(handleMessage);

    return () => {
      wsRef.current?.close();
    };
  }, []);

  return { alerts, messages, onPipelineChat, onAgentUpdate, onAgentLog, onAgentDetail, onApprovalRequest };
}
