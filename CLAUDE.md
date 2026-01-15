# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AI chat agent with React frontend and FastAPI + LangChain backend. Uses WebSocket for real-time streaming responses.

## Development Commands

### Backend (FastAPI)
```bash
cd backend
source venv/bin/activate        # Activate virtualenv
pip install -r requirements.txt # Install dependencies
uvicorn app.main:app --reload --port 8000  # Run dev server
```

### Frontend (React + Vite)
```bash
cd frontend
npm install      # Install dependencies
npm run dev      # Dev server at localhost:5173
npm run build    # Build (tsc + vite build)
npm run lint     # ESLint
```

### Environment Setup
Backend requires `.env` file with `OPENAI_API_KEY` and `MODEL_NAME`.

## Architecture

### Data Flow
```
Frontend (React) ←WebSocket→ Backend (FastAPI) → LangChain Agent → OpenAI
```

### LangChain Agent (Latest API)
Uses `create_agent` with `InMemorySaver` checkpointer for conversation memory:
- `thread_id` based conversation management
- `astream` with `stream_mode="messages"` for streaming
- Memory persisted via LangGraph checkpointer

### WebSocket Protocol
Messages flow through `/api/chat/stream` with event types:
- `start`: Response beginning, includes `conversation_id`
- `chunk`: Streaming content piece
- `end`: Response complete
- `error`: Error message

### Key Integration Points
- **Frontend `useChat` hook** (`src/hooks/useChat.ts`): WebSocket connection, message state, streaming assembly
- **Backend `AgentService`** (`app/services/agent.py`): LangChain `create_agent` with `InMemorySaver`
- **Chat API** (`app/api/chat.py`): REST endpoints and WebSocket handler

### Conversation Management
Conversations use `thread_id` for LangGraph checkpointer. Memory is automatically managed by the agent.

## TypeScript Notes
Uses `verbatimModuleSyntax` - import types with `import type { ... }` syntax.
