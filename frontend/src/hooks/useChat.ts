import { useState, useCallback, useRef, useEffect } from 'react';
import type { Message, WebSocketMessage, ToolCall, Todo, AgentType } from '../types';
import { createWebSocket } from '../services/chatService';

export const useChat = (agentType: AgentType = 'supervisor') => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [todos, setTodos] = useState<Todo[]>([]);
  const wsRef = useRef<WebSocket | null>(null);
  const currentResponseRef = useRef<string>('');
  const currentToolCallsRef = useRef<ToolCall[]>([]);
  const toolResultsRef = useRef<Map<string, string>>(new Map()); // tool_call_id -> result
  const agentTypeRef = useRef<AgentType>(agentType);
  const reconnectTimeoutRef = useRef<number | null>(null);
  const connectWebSocketRef = useRef<(() => void) | null>(null);

  // Update agentType ref when it changes
  useEffect(() => {
    agentTypeRef.current = agentType;
  }, [agentType]);

  const connectWebSocket = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return;

    // Clear any existing reconnect timeout
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }

    wsRef.current = createWebSocket();

    wsRef.current.onmessage = (event) => {
      const data: WebSocketMessage = JSON.parse(event.data);

      console.log('data', data);

      switch (data.type) {
        case 'start':
          if (data.conversation_id) {
            setConversationId(data.conversation_id);
          }
          currentResponseRef.current = '';
          currentToolCallsRef.current = [];
          toolResultsRef.current.clear();
          setTodos([]);
          setMessages((prev) => [
            ...prev,
            {
              id: Date.now().toString(),
              role: 'assistant',
              content: '',
              timestamp: new Date(),
              toolCalls: [],
              todos: [],
            },
          ]);
          break;

        case 'tool_call':
          if (data.tool_name) {
            const toolCall: ToolCall = {
              name: data.tool_name,
              args: data.tool_args || {},
              tool_call_id: data.tool_call_id,
            };
            currentToolCallsRef.current = [...currentToolCallsRef.current, toolCall];
            setMessages((prev) => {
              const updated = [...prev];
              const lastMessage = updated[updated.length - 1];
              if (lastMessage && lastMessage.role === 'assistant') {
                lastMessage.toolCalls = [...currentToolCallsRef.current];
              }
              return updated;
            });
          }
          break;

        case 'tool_result':
          if (data.result && data.tool_call_id) {
            // 도구 결과를 맵에 저장
            toolResultsRef.current.set(data.tool_call_id, data.result);
            
            // 해당 도구 호출에 결과 연결
            const toolCall = currentToolCallsRef.current.find(
              (tc) => tc.tool_call_id === data.tool_call_id
            );
            if (toolCall) {
              toolCall.result = data.result;
            }
            
            // 메시지 업데이트
            setMessages((prev) => {
              const updated = [...prev];
              const lastMessage = updated[updated.length - 1];
              if (lastMessage && lastMessage.role === 'assistant' && lastMessage.toolCalls) {
                const toolCalls = lastMessage.toolCalls.map((tc) => {
                  if (tc.tool_call_id === data.tool_call_id) {
                    return { ...tc, result: data.result };
                  }
                  return tc;
                });
                lastMessage.toolCalls = toolCalls;
              }
              return updated;
            });
          }
          break;

        case 'chunk':
          if (data.content) {
            currentResponseRef.current += data.content;
            setMessages((prev) => {
              const updated = [...prev];
              const lastMessage = updated[updated.length - 1];
              if (lastMessage && lastMessage.role === 'assistant') {
                lastMessage.content = currentResponseRef.current;
              }
              return updated;
            });
          }
          break;

        case 'todos':
          if (data.todos) {
            setTodos(data.todos);
            setMessages((prev) => {
              const updated = [...prev];
              const lastMessage = updated[updated.length - 1];
              if (lastMessage && lastMessage.role === 'assistant') {
                lastMessage.todos = data.todos;
              }
              return updated;
            });
          }
          break;

        case 'step_change':
          // 단계 변경 알림을 메시지로 추가
          if (data.step && data.step_name && data.message) {
            setMessages((prev) => [
              ...prev,
              {
                id: `step-${Date.now()}`,
                role: 'assistant',
                content: `📋 **${data.step_name}**\n\n${data.message}`,
                timestamp: new Date(),
                toolCalls: [],
                todos: [],
              },
            ]);
          }
          break;

        case 'end':
          setIsLoading(false);
          break;
      }
    };

    wsRef.current.onerror = () => {
      setIsLoading(false);
    };

    wsRef.current.onclose = () => {
      reconnectTimeoutRef.current = window.setTimeout(() => {
        if (wsRef.current?.readyState !== WebSocket.OPEN && connectWebSocketRef.current) {
          connectWebSocketRef.current();
        }
      }, 1000);
    };
  }, []);

  // Store connectWebSocket in ref
  useEffect(() => {
    connectWebSocketRef.current = connectWebSocket;
  }, [connectWebSocket]);

  useEffect(() => {
    connectWebSocket();
    return () => {
      wsRef.current?.close();
    };
  }, [connectWebSocket]);

  const sendMessage = useCallback(
    (content: string) => {
      if (!content.trim() || isLoading) return;

      const userMessage: Message = {
        id: Date.now().toString(),
        role: 'user',
        content: content.trim(),
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, userMessage]);
      setIsLoading(true);

      if (wsRef.current?.readyState === WebSocket.OPEN) {
        wsRef.current.send(
          JSON.stringify({
            message: content.trim(),
            conversation_id: conversationId,
            agent_type: agentTypeRef.current,
          })
        );
      }
    },
    [conversationId, isLoading]
  );

  const clearMessages = useCallback(() => {
    setMessages([]);
    setConversationId(null);
  }, []);

  return {
    messages,
    isLoading,
    conversationId,
    todos,
    sendMessage,
    clearMessages,
  };
};
