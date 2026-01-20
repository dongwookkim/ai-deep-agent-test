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
  analyze_rfp_document_tool: '📋 RFP 문서 분석',
  extract_requirements_tool: '📝 요구사항 추출',
  search_reference_materials: '🔍 참고 자료 검색',
  create_proposal_outline_tool: '📋 제안서 개요 생성',
  write_proposal_section: '✍️ 섹션 작성',
  generate_proposal_content: '📄 콘텐츠 생성',
  record_rfp_analysis: '✅ RFP 분석 기록',
  record_proposal_design: '✅ 제안서 설계 기록',
};

const STEP_LABELS: Record<string, string> = {
  requirements_collector: '📝 요구사항 수집',
  proposal_designer: '🎨 제안서 설계',
  proposal_writer: '✍️ 제안서 작성',
};

export const MessageItem = ({ message }: MessageItemProps) => {
  const isUser = message.role === 'user';
  const hasToolCalls = message.toolCalls && message.toolCalls.length > 0;
  
  // 단계 변경 메시지인지 확인 (메시지 내용에 "**"로 감싸진 단계 이름이 있는지)
  const isStepChange = !isUser && message.content.includes('**') && 
    (message.content.includes('요구사항 수집') || 
     message.content.includes('제안서 설계') || 
     message.content.includes('제안서 작성'));

  return (
    <div className={`message-item ${isUser ? 'user' : 'assistant'} ${isStepChange ? 'step-change' : ''}`}>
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
                <div className="tool-call-header">
                  <span className="tool-call-label">
                    {TOOL_LABELS[tool.name] || `🔧 ${tool.name}`}
                  </span>
                  {tool.result && (
                    <span className="tool-call-status">✓ 완료</span>
                  )}
                </div>
                {Object.keys(tool.args).length > 0 && (
                  <div className="tool-call-args">
                    <span className="tool-call-args-label">입력:</span>
                    <div className="tool-call-args-value">
                      {Object.entries(tool.args).map(([key, value]) => (
                        <div key={key} className="tool-call-arg-item">
                          <span className="tool-call-arg-key">{key}:</span>
                          <span className="tool-call-arg-value">
                            {typeof value === 'string' 
                              ? (value.length > 100 ? `${value.slice(0, 100)}...` : value)
                              : JSON.stringify(value).slice(0, 100)}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
                {tool.result && (
                  <div className="tool-call-result">
                    <span className="tool-call-result-label">결과:</span>
                    <div className="tool-call-result-content">
                      {tool.result.length > 200 
                        ? `${tool.result.slice(0, 200)}...` 
                        : tool.result}
                    </div>
                  </div>
                )}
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
