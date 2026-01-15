import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import type { Message } from '../types';
import './MessageItem.css';

interface MessageItemProps {
  message: Message;
}

const TOOL_LABELS: Record<string, string> = {
  search_web: '🔍 웹 검색',
  analyze_rfp: '📋 RFP 분석',
  create_presentation: '📊 PPT 작성',
};

export const MessageItem = ({ message }: MessageItemProps) => {
  const isUser = message.role === 'user';
  const hasToolCalls = message.toolCalls && message.toolCalls.length > 0;

  return (
    <div className={`message-item ${isUser ? 'user' : 'assistant'}`}>
      <div className="message-avatar">
        {isUser ? (
          <div className="avatar user-avatar">U</div>
        ) : (
          <div className="avatar ai-avatar">AI</div>
        )}
      </div>
      <div className="message-content">
        {!isUser && hasToolCalls && (
          <div className="tool-calls">
            {message.toolCalls!.map((tool, index) => (
              <div key={index} className="tool-call-item">
                <span className="tool-call-label">
                  {TOOL_LABELS[tool.name] || `🔧 ${tool.name}`}
                </span>
                {'request' in tool.args && tool.args.request ? (
                  <span className="tool-call-args">
                    {String(tool.args.request).slice(0, 50)}
                    {String(tool.args.request).length > 50 ? '...' : ''}
                  </span>
                ) : null}
              </div>
            ))}
          </div>
        )}
        {isUser ? (
          <p>{message.content}</p>
        ) : (
          <ReactMarkdown remarkPlugins={[remarkGfm]}>
            {message.content || '...'}
          </ReactMarkdown>
        )}
      </div>
    </div>
  );
};
