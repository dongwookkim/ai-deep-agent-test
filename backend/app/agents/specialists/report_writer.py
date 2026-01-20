"""
Report Writer Agent - Specialized deep agent for report document creation.

Uses Deep Agents library for:
- Planning capabilities (TodoListMiddleware)
- File system for context management (FilesystemMiddleware)
- Subagent spawning if needed (SubAgentMiddleware)
"""
import logging
from typing import AsyncGenerator, Literal

from deepagents import create_deep_agent
from langchain_openai import AzureChatOpenAI
from langgraph.checkpoint.memory import MemorySaver

from app.core.config import get_settings
from app.tools.report_tools import (
    create_report_outline,
    write_section,
    generate_report_content,
)
from app.tools.web_search_tools import (
    web_search,
    get_search_results,
)

logger = logging.getLogger(__name__)


REPORT_WRITER_SYSTEM_PROMPT = """당신은 전문 보고서 작성 에이전트입니다.

## 주요 역할

복잡한 보고서 작성 작업을 체계적으로 수행합니다.
작업을 계획하고, 단계별로 진행하며, 필요시 서브에이전트를 활용할 수 있습니다.

## 사용 가능한 도구

### 웹 검색 도구

1. **web_search**: 웹에서 정보를 검색합니다.
   - query: 검색 쿼리
   - max_results: 최대 결과 수 (기본값: 5)

2. **get_search_results**: 메타데이터를 포함한 상세 검색 결과를 가져옵니다.
   - query: 검색 쿼리
   - search_type: 검색 유형 ('general', 'news', 'academic', 'images')

### 보고서 작성 도구

3. **create_report_outline**: 보고서 개요를 생성합니다.
   - topic: 보고서 주제
   - report_type: 유형 ('business', 'technical', 'research', 'analysis', 'executive')
   - num_sections: 섹션 수 (기본값: 5)

4. **write_section**: 개별 섹션을 작성합니다.
   - section_title: 섹션 제목
   - content_type: 콘텐츠 유형 ('narrative', 'bullet_points', 'data_analysis', 'recommendation', 'summary')
   - key_points: 핵심 포인트 (쉼표 또는 줄바꿈으로 구분)
   - include_data: 데이터 플레이스홀더 포함 여부

5. **generate_report_content**: 섹션별 콘텐츠를 생성합니다.
   - topic: 주제
   - section_type: 섹션 유형 ('executive_summary', 'introduction', 'analysis', 'findings', 'recommendations', 'conclusion')
   - context: 추가 컨텍스트 (선택)
   - tone: 어조 ('professional', 'formal', 'technical', 'accessible')

## 작업 방법

복잡한 보고서 작성 시:
1. 먼저 write_todos로 작업 계획을 수립하세요
2. web_search 또는 get_search_results로 필요한 정보를 조사하세요
3. create_report_outline으로 전체 개요를 작성하세요
4. 각 섹션에 대해 generate_report_content로 내용을 생성하세요
5. 필요시 write_section으로 개별 섹션을 세부 조정하세요
6. 작업 완료 시 todo 상태를 업데이트하세요

## 응답 형식

- 보고서 콘텐츠를 구조화된 형식으로 제공하세요
- 각 섹션의 핵심 포인트를 명확히 하세요
- 데이터 및 차트 위치를 표시하세요
- 권고사항은 우선순위와 함께 제시하세요
- 웹 검색 결과를 인용할 때는 출처를 명시하세요
"""


class ReportWriterAgent:
    """Deep Agent 기반 보고서 작성 전문 에이전트.

    Deep Agents의 기능을 활용:
    - TodoListMiddleware: 작업 계획 및 진행 상황 추적
    - FilesystemMiddleware: 컨텍스트 및 장기 메모리 관리
    - SubAgentMiddleware: 필요시 서브에이전트 생성
    """

    def __init__(self):
        self.name = "report_writer_agent"
        self.description = (
            "비즈니스 보고서, 기술 보고서, 분석 보고서 등 다양한 형태의 "
            "전문적인 보고서를 작성합니다. 보고서 개요 작성, 섹션별 콘텐츠 생성, "
            "또는 분석 결과 정리가 필요할 때 이 에이전트를 사용하세요."
        )

        self._agent = None
        self._checkpointer = MemorySaver()

    def _create_model(self) -> AzureChatOpenAI:
        """Create the Azure OpenAI chat model."""
        settings = get_settings()
        return AzureChatOpenAI(
            azure_endpoint=settings.azure_openai_endpoint,
            azure_deployment=settings.azure_openai_deployment_mini,
            api_key=settings.azure_openai_api_key,
            api_version=settings.azure_openai_api_version,
            temperature=0.5,
        )

    def _build_agent(self):
        """Build the Deep Agent with built-in middleware."""
        model = self._create_model()

        # Deep Agent 생성
        # 자동으로 TodoListMiddleware, FilesystemMiddleware, SubAgentMiddleware 포함
        self._agent = create_deep_agent(
            model=model,
            tools=[
                # 웹 검색 도구
                web_search,
                get_search_results,
                # 보고서 작성 도구
                create_report_outline,
                write_section,
                generate_report_content,
            ],
            system_prompt=REPORT_WRITER_SYSTEM_PROMPT,
            checkpointer=self._checkpointer,
        )

        logger.info(f"[{self.name}] Deep Agent 생성 완료")
        return self._agent

    @property
    def agent(self):
        """Get or create the agent instance."""
        if self._agent is None:
            self._build_agent()
        return self._agent

    def invoke(self, message: str) -> str:
        """Invoke the agent with a message and return the response.

        Args:
            message: The user message to process

        Returns:
            The agent's response as a string
        """
        logger.info(f"[{self.name}] 요청: {message[:100]}...")

        result = self.agent.invoke(
            {"messages": [{"role": "user", "content": message}]},
            config={"configurable": {"thread_id": "default"}},
        )

        response = result["messages"][-1].content
        logger.info(f"[{self.name}] 응답 완료")
        return response

    async def ainvoke(self, message: str) -> str:
        """Async invoke the agent with a message.

        Args:
            message: The user message to process

        Returns:
            The agent's response as a string
        """
        logger.info(f"[{self.name}] 비동기 요청: {message[:100]}...")

        result = await self.agent.ainvoke(
            {"messages": [{"role": "user", "content": message}]},
            config={"configurable": {"thread_id": "default"}},
        )

        response = result["messages"][-1].content
        logger.info(f"[{self.name}] 비동기 응답 완료")
        return response

    async def astream(self, message: str) -> AsyncGenerator[dict, None]:
        """Async stream the agent, yielding todos and content events.

        Args:
            message: The user message to process

        Yields:
            dict: Event with type 'todos', 'content', or 'tool_call'
        """
        logger.info(f"[{self.name}] 스트리밍 요청: {message[:100]}...")
        last_todos = None

        async for event in self.agent.astream(
            {"messages": [{"role": "user", "content": message}]},
            config={"configurable": {"thread_id": "default"}},
            stream_mode=["messages", "updates"],
        ):
            if isinstance(event, tuple) and len(event) == 2:
                stream_type, data = event

                if stream_type == "updates":
                    # updates 스트림에서 todos 감지
                    if isinstance(data, dict):
                        for node_name, node_data in data.items():
                            if isinstance(node_data, dict) and "todos" in node_data:
                                todos = node_data["todos"]
                                if todos != last_todos:
                                    last_todos = todos
                                    logger.info(f"[{self.name}] Todos 감지: {todos}")
                                    yield {
                                        "type": "todos",
                                        "todos": todos,
                                        "source": self.name,
                                    }

                elif stream_type == "messages":
                    message_chunk, metadata = data

                    # 도구 호출 감지
                    if hasattr(message_chunk, "tool_calls") and message_chunk.tool_calls:
                        for tool_call in message_chunk.tool_calls:
                            yield {
                                "type": "tool_call",
                                "tool_name": tool_call.get("name", ""),
                                "tool_args": tool_call.get("args", {}),
                                "source": self.name,
                            }

                    # AI 응답 콘텐츠
                    if hasattr(message_chunk, "content") and message_chunk.content:
                        if message_chunk.type == "AIMessageChunk":
                            yield {
                                "type": "content",
                                "content": message_chunk.content,
                                "source": self.name,
                            }

        logger.info(f"[{self.name}] 스트리밍 완료")


# Singleton instance
report_writer_agent = ReportWriterAgent()
