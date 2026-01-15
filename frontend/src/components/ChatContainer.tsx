import { useState } from 'react';
import { useChat } from '../hooks/useChat';
import { useTheme } from '../hooks/useTheme';
import { Sidebar } from './Sidebar';
import { MessageList } from './MessageList';
import { ChatInput } from './ChatInput';
import { TodoPanel } from './TodoPanel';
import './ChatContainer.css';

export const ChatContainer = () => {
  const { messages, isLoading, todos, sendMessage, clearMessages } = useChat();
  const { theme, toggleTheme } = useTheme();
  const [sidebarOpen, setSidebarOpen] = useState(true);

  const handleNewChat = () => {
    clearMessages();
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
        </header>

        {todos.length > 0 && <TodoPanel todos={todos} />}
        <MessageList messages={messages} isLoading={isLoading} />
        <ChatInput onSend={sendMessage} isLoading={isLoading} />
      </main>
    </div>
  );
};
