export interface ToolCall {
  name: string;
  args: Record<string, unknown>;
}

export interface Todo {
  content: string;
  status: 'pending' | 'in_progress' | 'completed';
}

export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  toolCalls?: ToolCall[];
  todos?: Todo[];
}

export interface Conversation {
  id: string;
  title: string;
  messages: Message[];
  createdAt: Date;
}

export interface ChatState {
  messages: Message[];
  isLoading: boolean;
  conversationId: string | null;
}

export interface WebSocketMessage {
  type: 'start' | 'chunk' | 'end' | 'tool_call' | 'todos' | 'error';
  content?: string;
  conversation_id?: string;
  tool_name?: string;
  tool_args?: Record<string, unknown>;
  todos?: Todo[];
}
