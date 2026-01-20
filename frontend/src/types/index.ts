export interface ToolCall {
  name: string;
  args: Record<string, unknown>;
  result?: string;
  tool_call_id?: string;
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

export type AgentType = 'supervisor' | 'handoff';

export type ProposalStep = 'requirements_collector' | 'proposal_designer' | 'proposal_writer';

export interface StepChangeData {
  step: ProposalStep;
  step_name: string;
  message: string;
  data?: Record<string, unknown>;
}

export interface WebSocketMessage {
  type: 'start' | 'chunk' | 'end' | 'tool_call' | 'tool_result' | 'todos' | 'error' | 'step_change';
  content?: string;
  conversation_id?: string;
  agent_type?: AgentType;
  tool_name?: string;
  tool_args?: Record<string, unknown>;
  result?: string;
  tool_call_id?: string;
  todos?: Todo[];
  step?: ProposalStep;
  step_name?: string;
  message?: string;
  data?: Record<string, unknown>;
}
