import type { Todo } from '../types';
import './TodoPanel.css';

interface TodoPanelProps {
  todos: Todo[];
}

const STATUS_ICONS: Record<Todo['status'], string> = {
  pending: '⏳',
  in_progress: '🔄',
  completed: '✅',
};

const STATUS_LABELS: Record<Todo['status'], string> = {
  pending: '대기',
  in_progress: '진행중',
  completed: '완료',
};

export const TodoPanel = ({ todos }: TodoPanelProps) => {
  const completedCount = todos.filter((t) => t.status === 'completed').length;
  const progress = todos.length > 0 ? (completedCount / todos.length) * 100 : 0;

  return (
    <div className="todo-panel">
      <div className="todo-panel-header">
        <span className="todo-panel-title">진행 상황</span>
        <span className="todo-panel-progress">
          {completedCount}/{todos.length}
        </span>
      </div>

      <div className="todo-progress-bar">
        <div
          className="todo-progress-fill"
          style={{ width: `${progress}%` }}
        />
      </div>

      <div className="todo-list">
        {todos.map((todo, index) => (
          <div key={index} className={`todo-item todo-${todo.status}`}>
            <span className="todo-icon">{STATUS_ICONS[todo.status]}</span>
            <span className="todo-content">{todo.content}</span>
            <span className="todo-status">{STATUS_LABELS[todo.status]}</span>
          </div>
        ))}
      </div>
    </div>
  );
};
