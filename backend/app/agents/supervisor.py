"""
Supervisor Agent - Main agent that coordinates specialized sub-agents.

This implements the subagents architecture pattern where the supervisor
coordinates subagents by calling them as tools.
"""
from typing import AsyncGenerator, Callable
import uuid
import logging

from langchain.agents import create_agent
from langchain.agents.middleware import (
    wrap_tool_call,
    wrap_model_call,
    before_agent,
    AgentState,
    ModelRequest,
    ModelResponse,
    TodoListMiddleware,
)
from langchain.tools import tool
from langchain_openai import AzureChatOpenAI
from langchain.messages import HumanMessage, ToolMessage, AIMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from app.core.config import get_settings

logger = logging.getLogger(__name__)

from app.agents.specialists import (
    web_search_agent,
    rfp_analyzer_agent,
    report_writer_agent,
)


# 사용자 질의 로깅 미들웨어
@before_agent
def log_user_query(state: AgentState, runtime) -> dict | None:
    """에이전트 실행 전 사용자 질의를 로깅하는 미들웨어."""
    messages = state.get("messages", [])
    if messages:
        last_message = messages[-1]
        if hasattr(last_message, "content"):
            logger.info(f"[사용자 질의] {last_message.content}")
    return None


# 도구 호출 로깅 미들웨어
@wrap_tool_call
async def log_tool_calls(
    request,
    handler: Callable[[any], ToolMessage | Command],
) -> ToolMessage | Command:
    """도구 호출을 로깅하는 미들웨어."""
    tool_name = request.tool_call["name"]
    tool_args = request.tool_call["args"]

    logger.info(f"[도구 호출] {tool_name}")
    logger.info(f"[도구 인자] {tool_args}")

    try:
        result = await handler(request)
        logger.info(f"[도구 완료] {tool_name} - 성공")
        return result
    except Exception as e:
        logger.error(f"[도구 실패] {tool_name} - {e}")
        raise


# 모델 호출 로깅 미들웨어
@wrap_model_call
async def log_model_calls(
    request: ModelRequest,
    handler: Callable[[ModelRequest], ModelResponse],
) -> ModelResponse:
    """모델 입출력을 로깅하는 미들웨어."""
    try:
        # 입력 메시지 로깅
        messages = request.messages
        logger.info(f"[모델 입력] 메시지 수: {len(messages)}")
        for i, msg in enumerate(messages):
            msg_type = type(msg).__name__
            content = str(getattr(msg, "content", "") or "")
            # 긴 내용은 잘라서 표시
            content_preview = content[:200] + "..." if len(content) > 200 else content
            logger.info(f"  [{i}] {msg_type}: {content_preview}")
    except Exception as e:
        logger.warning(f"[모델 입력 로깅 실패] {e}")

    # 모델 호출 실행
    response = await handler(request)

    try:
        # 출력 로깅 - response 구조에 따라 다르게 처리
        output_message = getattr(response, "message", None) or response
        output_content = str(getattr(output_message, "content", "") or "")
        output_preview = output_content[:200] + "..." if len(output_content) > 200 else output_content
        logger.info(f"[모델 출력] {output_preview}")

        # 도구 호출이 있는 경우
        tool_calls = getattr(output_message, "tool_calls", None)
        if tool_calls:
            for tc in tool_calls:
                tool_name = tc.get("name", "unknown") if isinstance(tc, dict) else getattr(tc, "name", "unknown")
                logger.info(f"[모델 출력 - 도구 호출] {tool_name}")
    except Exception as e:
        logger.warning(f"[모델 출력 로깅 실패] {e}")

    return response


# Wrap sub-agents as tools for the supervisor (async)
@tool
async def search_web(request: str) -> str:
    """웹에서 정보를 검색합니다.

    다음과 같은 경우에 사용하세요:
    - 최신 정보 검색
    - 주제 조사
    - 사실 확인
    - 인터넷에서 데이터 수집

    Args:
        request: 검색할 내용에 대한 자연어 설명.
                 필요한 정보를 구체적으로 명시하세요.

    Returns:
        웹에서 검색한 결과와 종합된 정보.
    """
    return await web_search_agent.ainvoke(request)


@tool
async def analyze_rfp(request: str) -> str:
    """RFP(제안요청서) 문서를 분석합니다.

    다음과 같은 경우에 사용하세요:
    - RFP 문서 분석 및 핵심 정보 추출
    - 요구사항 식별 (기술적, 기능적, 규정 준수)
    - 중요 날짜, 마감일, 평가 기준 파악
    - RFP 요약 또는 위험 평가

    Args:
        request: 분석할 RFP 내용 또는 필요한 분석에 대한 설명
                 (예: "이 RFP에서 모든 기술 요구사항을 추출해주세요: [내용]")

    Returns:
        종합 분석, 요구사항 목록 또는 RFP 요약.
    """
    return await rfp_analyzer_agent.ainvoke(request)


@tool
async def write_report(request: str) -> str:
    """보고서를 작성합니다.

    다음과 같은 경우에 사용하세요:
    - 비즈니스 보고서 작성
    - 기술 보고서 작성
    - 분석 보고서 작성
    - 연구 보고서 작성
    - 경영진 요약 보고서 작성

    Args:
        request: 필요한 보고서에 대한 설명.
                 주제, 보고서 유형(비즈니스/기술/분석/연구/경영진),
                 대상 독자, 포함할 섹션 등을 명시하세요.

    Returns:
        구조화된 형식의 보고서 개요, 섹션별 콘텐츠, 권고사항.
    """
    return await report_writer_agent.ainvoke(request)


SUPERVISOR_SYSTEM_PROMPT = """당신은 전문 도구들을 활용하는 AI 어시스턴트입니다.

## 사용 가능한 도구

1. **write_todos**: 작업 계획 및 진행 상황 관리
   - 사용 시점: 3단계 이상의 복잡한 작업을 수행할 때
   - 반드시 다른 도구를 사용하기 전에 먼저 작업 계획을 수립하세요

2. **search_web**: 웹 검색
   - 사용 시점: 검색, 조사, 최신 정보, 뉴스, 사실 확인이 필요할 때

3. **analyze_rfp**: RFP 분석
   - 사용 시점: 제안요청서 분석, 요구사항 추출, 문서 분석이 필요할 때

4. **write_report**: 보고서 작성
   - 사용 시점: 비즈니스/기술/분석/연구 보고서 작성이 필요할 때

## 규칙

- **복잡한 작업(3단계 이상)은 반드시 write_todos로 작업 계획을 먼저 수립하세요**
- 사용자가 검색, 조사, 찾아달라고 하면 반드시 search_web 도구를 사용하세요
- 사용자가 RFP나 제안요청서를 언급하면 반드시 analyze_rfp 도구를 사용하세요
- 사용자가 보고서, 리포트, 분석서 작성을 요청하면 반드시 write_report 도구를 사용하세요
- 도구를 사용할 수 있는 상황에서는 항상 도구를 사용하세요

## 작업 진행 방식

복잡한 요청을 받으면:
1. write_todos로 작업 목록 생성 (첫 번째 항목을 "in_progress"로 설정)
2. 각 단계를 수행하며 완료 시 해당 항목을 "completed"로 업데이트
3. 다음 항목을 "in_progress"로 변경
4. 모든 작업 완료 후 최종 응답 제공
"""


class SupervisorAgent:
    """Main supervisor agent that coordinates specialized sub-agents."""

    def __init__(self):
        settings = get_settings()

        # Initialize Azure OpenAI chat model
        self.model = AzureChatOpenAI(
            azure_endpoint=settings.azure_openai_endpoint,
            azure_deployment=settings.azure_openai_deployment_mini,
            api_key=settings.azure_openai_api_key,
            api_version=settings.azure_openai_api_version,
            temperature=0.1,
        )

        # Create checkpointer for conversation memory
        self.checkpointer = InMemorySaver()

        # Sub-agent tools
        self.subagent_tools = [
            search_web,
            analyze_rfp,
            write_report,
        ]

        # Create the supervisor agent with sub-agent tools and middleware
        self.agent = create_agent(
            model=self.model,
            tools=self.subagent_tools,
            system_prompt=SUPERVISOR_SYSTEM_PROMPT,
            checkpointer=self.checkpointer,
            middleware=[
                log_user_query,
                # log_model_calls,
                log_tool_calls,
                TodoListMiddleware(),
            ],
        )

        # Track active conversations
        self._conversations: set[str] = set()

    def get_or_create_conversation(self, conversation_id: str | None = None) -> str:
        """Get existing or create new conversation ID."""
        if conversation_id is None:
            conversation_id = str(uuid.uuid4())
        self._conversations.add(conversation_id)
        return conversation_id

    def get_conversations(self) -> list[dict]:
        """List all active conversations."""
        return [{"id": cid} for cid in self._conversations]

    def delete_conversation(self, conversation_id: str) -> bool:
        """Delete a conversation."""
        if conversation_id in self._conversations:
            self._conversations.discard(conversation_id)
            return True
        return False

    async def chat(self, message: str, conversation_id: str) -> str:
        """Send a message and get a response (non-streaming)."""
        config = {"configurable": {"thread_id": conversation_id}}

        result = await self.agent.ainvoke(
            {"messages": [HumanMessage(content=message)]},
            config=config,
        )

        return result["messages"][-1].content

    async def chat_stream(
        self, message: str, conversation_id: str
    ) -> AsyncGenerator[dict, None]:
        """Send a message and stream the response."""
        config = {"configurable": {"thread_id": conversation_id}}
        last_todos = None

        async for event in self.agent.astream(
            {"messages": [HumanMessage(content=message)]},
            config=config,
            stream_mode=["messages", "updates"],
        ):
            # stream_mode가 리스트일 때 event는 (stream_type, data) 튜플
            if isinstance(event, tuple) and len(event) == 2:
                stream_type, data = event

                if stream_type == "messages":
                    # messages 스트림: (message_chunk, metadata) 튜플
                    message_chunk, metadata = data

                    # 도구 호출 감지 (AIMessage 또는 AIMessageChunk)
                    if hasattr(message_chunk, "tool_calls") and message_chunk.tool_calls:
                        for tool_call in message_chunk.tool_calls:
                            yield {
                                "type": "tool_call",
                                "tool_name": tool_call.get("name", ""),
                                "tool_args": tool_call.get("args", {}),
                                "tool_call_id": tool_call.get("id", ""),
                            }

                    # 도구 실행 결과 감지 (ToolMessage)
                    if isinstance(message_chunk, ToolMessage) or (
                        hasattr(message_chunk, "type") and message_chunk.type == "tool"
                    ):
                        tool_result = getattr(message_chunk, "content", "")
                        tool_call_id = getattr(message_chunk, "tool_call_id", "")
                        
                        if tool_result:
                            yield {
                                "type": "tool_result",
                                "result": str(tool_result),
                                "tool_call_id": tool_call_id,
                            }

                    # AI 응답 콘텐츠
                    if hasattr(message_chunk, "content") and message_chunk.content:
                        message_type = getattr(message_chunk, "type", None)
                        if message_type == "AIMessageChunk" or isinstance(message_chunk, AIMessage):
                            yield {
                                "type": "content",
                                "content": message_chunk.content,
                            }

                elif stream_type == "updates":
                    # updates 스트림: 상태 업데이트 (todos 포함)
                    if isinstance(data, dict):
                        for node_name, node_data in data.items():
                            if isinstance(node_data, dict):
                                if "todos" in node_data:
                                    todos = node_data["todos"]
                                    logger.info(f"[Todos 감지] {todos}")
                                    # 변경된 경우에만 전송
                                    if todos != last_todos:
                                        last_todos = todos
                                        yield {
                                            "type": "todos",
                                            "todos": todos,
                                        }


# Singleton instance
supervisor_agent = SupervisorAgent()
