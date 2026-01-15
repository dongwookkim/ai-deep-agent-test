# AI Agent 프로젝트 작업 목록

## 프로젝트 개요

| 항목 | 내용 |
|------|------|
| **프로젝트명** | Simple AI Agent |
| **UI 참고** | Google Gemini |
| **프론트엔드** | React (Vite + TypeScript) |
| **백엔드** | FastAPI + LangChain |
| **통신 방식** | REST API + WebSocket (스트리밍) |

---

## Phase 1: 프로젝트 초기 설정

### 1.1 프론트엔드 설정
- [ ] Vite + React + TypeScript 프로젝트 생성
- [ ] 필수 의존성 설치
  - `axios` - API 통신
  - `react-markdown` - 마크다운 렌더링
  - `highlight.js` - 코드 하이라이팅
- [ ] 프로젝트 구조 설정
  ```
  frontend/
  ├── src/
  │   ├── components/
  │   ├── hooks/
  │   ├── services/
  │   ├── styles/
  │   └── types/
  ```

### 1.2 백엔드 설정
- [ ] Python 가상환경 생성 및 활성화
- [ ] 필수 의존성 설치
  - `fastapi` - 웹 프레임워크
  - `uvicorn` - ASGI 서버
  - `langchain` - LLM 프레임워크
  - `langchain-openai` - OpenAI 통합
  - `python-dotenv` - 환경변수 관리
- [ ] 프로젝트 구조 설정
  ```
  backend/
  ├── app/
  │   ├── api/
  │   ├── core/
  │   ├── services/
  │   └── main.py
  ├── .env
  └── requirements.txt
  ```

---

## Phase 2: 백엔드 개발

### 2.1 FastAPI 기본 설정
- [ ] FastAPI 앱 초기화 (`main.py`)
- [ ] CORS 미들웨어 설정
  ```python
  app.add_middleware(
      CORSMiddleware,
      allow_origins=["http://localhost:5173"],
      allow_credentials=True,
      allow_methods=["*"],
      allow_headers=["*"],
  )
  ```
- [ ] 환경변수 설정 (`.env`)
  - `OPENAI_API_KEY`
  - `MODEL_NAME`

### 2.2 LangChain 에이전트 구성
- [ ] LLM 클라이언트 설정 (ChatOpenAI)
- [ ] 메모리 설정 (InMemorySaver)
  ```python
  from langgraph.checkpoint.memory import InMemorySaver
  checkpointer = InMemorySaver()
  ```
- [ ] 에이전트 생성 및 도구 연결
- [ ] 대화 히스토리 관리 (thread_id 기반)

### 2.3 API 엔드포인트 구현
- [ ] `POST /api/chat` - 일반 채팅 요청
- [ ] `WebSocket /api/chat/stream` - 스트리밍 응답
- [ ] `GET /api/conversations` - 대화 목록 조회
- [ ] `DELETE /api/conversations/{id}` - 대화 삭제

---

## Phase 3: 프론트엔드 개발

### 3.1 레이아웃 구성 (Gemini 스타일)
- [ ] 메인 레이아웃 컴포넌트
  - 좌측 사이드바 (대화 목록)
  - 중앙 채팅 영역
- [ ] 반응형 디자인 적용
- [ ] 다크/라이트 테마 지원

### 3.2 핵심 컴포넌트 개발
- [ ] `ChatContainer` - 채팅 메인 컨테이너
- [ ] `MessageList` - 메시지 목록 표시
- [ ] `MessageItem` - 개별 메시지 (User/AI)
- [ ] `ChatInput` - 메시지 입력창
- [ ] `Sidebar` - 대화 히스토리 사이드바
- [ ] `TypingIndicator` - AI 응답 중 인디케이터

### 3.3 커스텀 훅 개발
- [ ] `useChat` - 채팅 상태 관리
- [ ] `useWebSocket` - WebSocket 연결 관리
- [ ] `useTheme` - 테마 전환

### 3.4 API 서비스 구현
- [ ] `chatService.ts` - 채팅 API 호출
- [ ] WebSocket 클라이언트 설정

---

## Phase 4: 스타일링

### 4.1 Gemini 스타일 UI 구현
- [ ] 채팅 버블 스타일
  - User: 우측 정렬, 파란색 배경
  - AI: 좌측 정렬, 회색 배경
- [ ] 입력창 스타일 (하단 고정, 둥근 모서리)
- [ ] 사이드바 스타일 (미니멀, 호버 효과)
- [ ] 스크롤바 커스터마이징

### 4.2 애니메이션
- [ ] 메시지 등장 애니메이션
- [ ] 타이핑 인디케이터 애니메이션
- [ ] 사이드바 토글 애니메이션

---

## Phase 5: 기능 고도화

### 5.1 마크다운 렌더링
- [ ] 코드 블록 하이라이팅
- [ ] 테이블 렌더링
- [ ] 링크 처리

### 5.2 사용자 경험 개선
- [ ] 메시지 복사 기능
- [ ] 새 대화 시작 버튼
- [ ] 대화 제목 자동 생성
- [ ] 로딩 상태 표시


---

## 기술 스택 요약

| 구분 | 기술 |
|------|------|
| **Frontend** | React 18, TypeScript, Vite |
| **Backend** | FastAPI, Python 3.11+ |
| **AI/LLM** | LangChain, OpenAI GPT |
| **통신** | REST API, WebSocket |
| **스타일** | CSS Modules / Tailwind |

---

## 예상 파일 구조

```
test-agent/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatContainer.tsx
│   │   │   ├── MessageList.tsx
│   │   │   ├── MessageItem.tsx
│   │   │   ├── ChatInput.tsx
│   │   │   ├── Sidebar.tsx
│   │   │   └── TypingIndicator.tsx
│   │   ├── hooks/
│   │   │   ├── useChat.ts
│   │   │   └── useWebSocket.ts
│   │   ├── services/
│   │   │   └── chatService.ts
│   │   ├── types/
│   │   │   └── index.ts
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── vite.config.ts
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── chat.py
│   │   ├── core/
│   │   │   └── config.py
│   │   ├── services/
│   │   │   └── agent.py
│   │   └── main.py
│   ├── requirements.txt
│   └── .env
└── TASK_LIST.md
```
