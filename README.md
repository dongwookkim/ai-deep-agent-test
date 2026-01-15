# AI Agent

A simple AI chat agent with React frontend and FastAPI + LangChain backend.

## Tech Stack

- **Frontend**: React 18, TypeScript, Vite
- **Backend**: FastAPI, LangChain, OpenAI
- **Communication**: REST API, WebSocket (Streaming)

## Project Structure

```
test-agent/
├── frontend/           # React frontend
│   ├── src/
│   │   ├── components/ # UI components
│   │   ├── hooks/      # Custom React hooks
│   │   ├── services/   # API services
│   │   ├── styles/     # Global styles
│   │   └── types/      # TypeScript types
│   └── package.json
├── backend/            # FastAPI backend
│   ├── app/
│   │   ├── api/        # API endpoints
│   │   ├── core/       # Configuration
│   │   └── services/   # Business logic
│   └── requirements.txt
└── README.md
```

## Quick Start

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env and add your OpenAI API key

# Run server
uvicorn app.main:app --reload --port 9000
```

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

### 3. Access

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/chat` | Send chat message |
| WebSocket | `/api/chat/stream` | Streaming chat |
| GET | `/api/conversations` | List conversations |
| DELETE | `/api/conversations/{id}` | Delete conversation |
| GET | `/health` | Health check |

## Features

- Real-time streaming responses via WebSocket
- Conversation memory (per session)
- Dark/Light theme toggle
- Markdown rendering with code highlighting
- Gemini-style UI design

## Environment Variables

Create a `.env` file in the `backend` directory:

```env
OPENAI_API_KEY=your-api-key-here
MODEL_NAME=gpt-4o-mini
```
