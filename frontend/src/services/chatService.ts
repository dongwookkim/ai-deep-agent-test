import axios from 'axios';

// 현재 호스트 기반으로 백엔드 URL 생성 (외부 접속 지원)
const getBackendHost = () => {
  const host = window.location.hostname;
  return host === 'localhost' || host === '127.0.0.1' ? 'localhost' : host;
};

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || `http://${getBackendHost()}:8000`;
const WS_BASE_URL = import.meta.env.VITE_WS_BASE_URL || `ws://${getBackendHost()}:8000`;

export const chatApi = axios.create({
  baseURL: API_BASE_URL,
});

export const sendMessage = async (message: string, conversationId?: string) => {
  const response = await chatApi.post('/api/chat', {
    message,
    conversation_id: conversationId,
  });
  return response.data;
};

export const getConversations = async () => {
  const response = await chatApi.get('/api/conversations');
  return response.data;
};

export const deleteConversation = async (conversationId: string) => {
  const response = await chatApi.delete(`/api/conversations/${conversationId}`);
  return response.data;
};

export const createWebSocket = (): WebSocket => {
  return new WebSocket(`${WS_BASE_URL}/api/chat/stream`);
};
