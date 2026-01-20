import { useState } from 'react';
import { useChat } from '../hooks/useChat';
import { useTheme } from '../hooks/useTheme';
import type { AgentType } from '../types';
import { Sidebar } from './Sidebar';
import { MessageList } from './MessageList';
import { ChatInput } from './ChatInput';
import { TodoPanel } from './TodoPanel';
import './ChatContainer.css';

export const ChatContainer = () => {
  const [agentType, setAgentType] = useState<AgentType>('supervisor');
  const { messages, isLoading, todos, sendMessage, clearMessages } = useChat(agentType);
  const { theme, toggleTheme } = useTheme();
  const [sidebarOpen, setSidebarOpen] = useState(true);

  const handleNewChat = () => {
    clearMessages();
  };

  const handleAgentChange = (newAgentType: AgentType) => {
    setAgentType(newAgentType);
    clearMessages(); // 에이전트 변경 시 대화 초기화
  };

  return (
    <div className="chat-container">
      <Sidebar
        isOpen={sidebarOpen}
        onNewChat={handleNewChat}
        onToggleTheme={toggleTheme}
        theme={theme}
      />

      <main className="chat-main">
        <header className="chat-header">
          <button
            className="menu-button"
            onClick={() => setSidebarOpen(!sidebarOpen)}
          >
            <svg viewBox="0 0 24 24" fill="currentColor">
              <path d="M3 18h18v-2H3v2zm0-5h18v-2H3v2zm0-7v2h18V6H3z" />
            </svg>
          </button>
          <h1>AI Agent</h1>
          <div className="agent-selector">
            <label htmlFor="agent-select" className="agent-selector-label">
              에이전트:
            </label>
            <select
              id="agent-select"
              className="agent-select"
              value={agentType}
              onChange={(e) => handleAgentChange(e.target.value as AgentType)}
            >
              <option value="supervisor">Supervisor</option>
              <option value="handoff">Handoff (제안서 작성)</option>
            </select>
          </div>
        </header>

        {todos.length > 0 && <TodoPanel todos={todos} />}
        <MessageList messages={messages} isLoading={isLoading} />
        <ChatInput onSend={sendMessage} isLoading={isLoading} />
      </main>
    </div>
  );
};
