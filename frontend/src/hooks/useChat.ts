import { useState, useCallback, useRef, useEffect } from 'react';
import type { Message, WebSocketMessage, ToolCall, Todo } from '../types';
import { createWebSocket } from '../services/chatService';

export const useChat = () => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [todos, setTodos] = useState<Todo[]>([]);
  const wsRef = useRef<WebSocket | null>(null);
  const currentResponseRef = useRef<string>('');
  const currentToolCallsRef = useRef<ToolCall[]>([]);

  const connectWebSocket = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return;

    wsRef.current = createWebSocket();

    wsRef.current.onmessage = (event) => {
      const data: WebSocketMessage = JSON.parse(event.data);

      switch (data.type) {
        case 'start':
          if (data.conversation_id) {
            setConversationId(data.conversation_id);
          }
          currentResponseRef.current = '';
          currentToolCallsRef.current = [];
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
            };
            currentToolCallsRef.current = [...currentToolCallsRef.current, toolCall];
            setMessages((prev) => {
              const updated = [...prev];
              const lastMessage = updated[updated.length - 1];
              if (lastMessage && lastMessage.role === 'assistant') {
                lastMessage.toolCalls = currentToolCallsRef.current;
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

        case 'end':
          setIsLoading(false);
          break;
      }
    };

    wsRef.current.onerror = () => {
      setIsLoading(false);
    };

    wsRef.current.onclose = () => {
      setTimeout(connectWebSocket, 1000);
    };
  }, []);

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
