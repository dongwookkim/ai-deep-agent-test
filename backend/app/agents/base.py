"""
Base Agent class for creating specialized agents.
"""
from abc import ABC
from typing import List, Optional, Callable
import logging

from langchain.agents import create_agent
from langchain.agents.middleware import (
    wrap_tool_call,
    wrap_model_call,
    ModelRequest,
    ModelResponse,
)
from langchain_openai import AzureChatOpenAI
from langchain.tools import BaseTool
from langchain.messages import ToolMessage
from langgraph.types import Command

from app.core.config import get_settings

logger = logging.getLogger(__name__)


def create_tool_logging_middleware(agent_name: str):
    """에이전트별 도구 호출 로깅 미들웨어 생성 (비동기 버전)."""

    @wrap_tool_call
    async def log_tool_calls(
        request,
        handler: Callable[[any], ToolMessage | Command],
    ) -> ToolMessage | Command:
        tool_name = request.tool_call["name"]
        tool_args = request.tool_call["args"]

        logger.info(f"[{agent_name}] 도구 호출: {tool_name}")
        logger.info(f"[{agent_name}] 도구 인자: {tool_args}")

        try:
            result = await handler(request)
            logger.info(f"[{agent_name}] 도구 완료: {tool_name} - 성공")
            return result
        except Exception as e:
            logger.error(f"[{agent_name}] 도구 실패: {tool_name} - {e}")
            raise

    return log_tool_calls


def create_model_logging_middleware(agent_name: str):
    """에이전트별 모델 호출 로깅 미들웨어 생성 (비동기 버전)."""

    @wrap_model_call
    async def log_model_calls(
        request: ModelRequest,
        handler: Callable[[ModelRequest], ModelResponse],
    ) -> ModelResponse:
        try:
            messages = request.messages
            logger.info(f"[{agent_name}] 모델 입력: 메시지 수 {len(messages)}")
            for i, msg in enumerate(messages):
                msg_type = type(msg).__name__
                content = str(getattr(msg, "content", "") or "")
                content_preview = content[:100] + "..." if len(content) > 100 else content
                logger.info(f"[{agent_name}]   [{i}] {msg_type}: {content_preview}")
        except Exception as e:
            logger.warning(f"[{agent_name}] 모델 입력 로깅 실패: {e}")

        response = await handler(request)

        try:
            output_message = getattr(response, "message", None) or response
            output_content = str(getattr(output_message, "content", "") or "")
            output_preview = output_content[:100] + "..." if len(output_content) > 100 else output_content
            logger.info(f"[{agent_name}] 모델 출력: {output_preview}")

            tool_calls = getattr(output_message, "tool_calls", None)
            if tool_calls:
                for tc in tool_calls:
                    tool_name = tc.get("name", "unknown") if isinstance(tc, dict) else getattr(tc, "name", "unknown")
                    logger.info(f"[{agent_name}] 모델 출력 - 도구 호출: {tool_name}")
        except Exception as e:
            logger.warning(f"[{agent_name}] 모델 출력 로깅 실패: {e}")

        return response

    return log_model_calls


class BaseAgent(ABC):
    """Abstract base class for all agents."""

    def __init__(
        self,
        name: str,
        description: str,
        system_prompt: str,
        tools: Optional[List[BaseTool]] = None,
        temperature: float = 0.7,
    ):
        self.name = name
        self.description = description
        self.system_prompt = system_prompt
        self.tools = tools or []
        self.temperature = temperature
        self._agent = None

    def _create_model(self) -> AzureChatOpenAI:
        """Create the Azure OpenAI chat model."""
        settings = get_settings()
        return AzureChatOpenAI(
            azure_endpoint=settings.azure_openai_endpoint,
            azure_deployment=settings.azure_openai_deployment_mini,
            api_key=settings.azure_openai_api_key,
            api_version=settings.azure_openai_api_version,
            temperature=self.temperature,
        )

    def _build_agent(self):
        """Build the LangChain agent with logging middleware."""
        model = self._create_model()

        # 에이전트별 로깅 미들웨어 생성
        tool_logging = create_tool_logging_middleware(self.name)
        model_logging = create_model_logging_middleware(self.name)

        self._agent = create_agent(
            model=model,
            tools=self.tools,
            system_prompt=self.system_prompt,
            middleware=[model_logging, tool_logging],
        )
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
        result = self.agent.invoke({
            "messages": [{"role": "user", "content": message}]
        })
        return result["messages"][-1].content

    async def ainvoke(self, message: str) -> str:
        """Async invoke the agent with a message.

        Args:
            message: The user message to process

        Returns:
            The agent's response as a string
        """
        result = await self.agent.ainvoke({
            "messages": [{"role": "user", "content": message}]
        })
        return result["messages"][-1].content
