"""
Proposal Writing Expert Agent - Handoff Pattern Implementation

This agent implements the state machine pattern (handoff pattern) for proposal writing.
It progresses through three stages:
1. Requirements Collection: Analyze RFP to extract requirements
2. Proposal Design: Search for reference materials and design proposal structure
3. Proposal Writing: Write the actual proposal document

Based on LangChain handoff pattern documentation:
https://docs.langchain.com/oss/python/langchain/multi-agent/handoffs-customer-support
"""
from typing import AsyncGenerator, Callable, Literal, NotRequired
import uuid
import logging

from langchain.agents import AgentState, create_agent
from langchain.agents.middleware import (
    wrap_tool_call,
    wrap_model_call,
    before_agent,
    ModelRequest,
    ModelResponse,
    TodoListMiddleware,
)
from langchain.tools import tool, ToolRuntime
from langchain_openai import AzureChatOpenAI
from langchain.messages import HumanMessage, ToolMessage, AIMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from app.core.config import get_settings
from app.tools.rfp_tools import analyze_rfp_document, extract_requirements, summarize_rfp
from app.tools.web_search_tools import web_search, get_search_results
from app.tools.report_tools import create_report_outline, write_section, generate_report_content

logger = logging.getLogger(__name__)


# Define the possible workflow steps
ProposalStep = Literal["requirements_collector", "proposal_designer", "proposal_writer"]


class ProposalState(AgentState):
    """State for proposal writing workflow."""
    current_step: NotRequired[ProposalStep]
    rfp_content: NotRequired[str]
    requirements_summary: NotRequired[str]
    proposal_outline: NotRequired[str]
    reference_materials: NotRequired[str]


# ============================================================================
# Tools that manage workflow state
# ============================================================================

@tool
def record_rfp_analysis(
    rfp_content: str,
    requirements_summary: str,
    runtime: ToolRuntime[None, ProposalState],
) -> Command:
    """RFP 분석 결과를 기록하고 제안서 설계 단계로 전환합니다.
    
    Args:
        rfp_content: 분석한 RFP 문서 내용
        requirements_summary: 추출된 요구사항 요약
    
    Returns:
        Command: 상태 업데이트 및 다음 단계로 전환
    """
    logger.info(f"[Proposal Agent] RFP 분석 완료, 요구사항 수집됨")
    return Command(
        update={
            "messages": [
                ToolMessage(
                    content=f"RFP 분석이 완료되었습니다. 요구사항이 수집되었습니다.\n\n요구사항 요약:\n{requirements_summary}",
                    tool_call_id=runtime.tool_call_id,
                )
            ],
            "rfp_content": rfp_content,
            "requirements_summary": requirements_summary,
            "current_step": "proposal_designer",  # State transition!
        }
    )


@tool
def record_proposal_design(
    proposal_outline: str,
    reference_materials: str,
    runtime: ToolRuntime[None, ProposalState],
) -> Command:
    """제안서 설계 결과를 기록하고 제안서 작성 단계로 전환합니다.
    
    Args:
        proposal_outline: 제안서 개요 구조
        reference_materials: 수집된 참고 자료 요약
    
    Returns:
        Command: 상태 업데이트 및 다음 단계로 전환
    """
    logger.info(f"[Proposal Agent] 제안서 설계 완료, 작성 단계로 전환")
    return Command(
        update={
            "messages": [
                ToolMessage(
                    content=f"제안서 설계가 완료되었습니다.\n\n제안서 개요:\n{proposal_outline}\n\n참고 자료:\n{reference_materials}",
                    tool_call_id=runtime.tool_call_id,
                )
            ],
            "proposal_outline": proposal_outline,
            "reference_materials": reference_materials,
            "current_step": "proposal_writer",  # State transition!
        }
    )


# ============================================================================
# Step-specific tools (wrapped from existing tools)
# ============================================================================

@tool
async def analyze_rfp_document_tool(document_content: str) -> str:
    """RFP 문서를 분석합니다. 요구사항 수집 단계에서 사용합니다.
    
    Args:
        document_content: 분석할 RFP 문서의 전체 내용
    
    Returns:
        RFP 분석 결과
    """
    logger.info(f"[Proposal Agent] RFP 문서 분석 중...")
    # analyze_rfp_document는 이미 @tool로 래핑된 StructuredTool이므로 invoke 사용
    return await analyze_rfp_document.ainvoke({"document_content": document_content})


@tool
async def extract_requirements_tool(document_content: str, requirement_type: str = "all") -> str:
    """RFP에서 요구사항을 추출합니다. 요구사항 수집 단계에서 사용합니다.
    
    Args:
        document_content: RFP 문서 내용
        requirement_type: 요구사항 유형 ('all', 'technical', 'functional', 'compliance')
    
    Returns:
        추출된 요구사항 목록
    """
    logger.info(f"[Proposal Agent] 요구사항 추출 중...")
    # extract_requirements는 이미 @tool로 래핑된 StructuredTool이므로 invoke 사용
    return await extract_requirements.ainvoke({
        "document_content": document_content,
        "requirement_type": requirement_type
    })


@tool
async def search_reference_materials(query: str, max_results: int = 5) -> str:
    """제안서 작성을 위한 참고 자료를 웹에서 검색합니다. 제안서 설계 단계에서 사용합니다.
    
    Args:
        query: 검색할 내용 (예: "클라우드 마이그레이션 베스트 프랙티스", "AI 솔루션 제안서 예시")
        max_results: 최대 결과 수 (기본값: 5)
    
    Returns:
        검색된 참고 자료
    """
    logger.info(f"[Proposal Agent] 참고 자료 검색 중: {query}")
    # web_search는 이미 @tool로 래핑된 StructuredTool이므로 ainvoke 사용
    return await web_search.ainvoke({"query": query, "max_results": max_results})


@tool
async def create_proposal_outline_tool(
    topic: str,
    report_type: str = "business",
    num_sections: int = 6
) -> str:
    """제안서 개요를 생성합니다. 제안서 설계 단계에서 사용합니다.
    
    Args:
        topic: 제안서 주제
        report_type: 보고서 유형 (기본값: "business")
        num_sections: 섹션 수 (기본값: 6)
    
    Returns:
        제안서 개요 구조
    """
    logger.info(f"[Proposal Agent] 제안서 개요 생성 중...")
    # create_report_outline는 이미 @tool로 래핑된 StructuredTool이므로 ainvoke 사용
    return await create_report_outline.ainvoke({
        "topic": topic,
        "report_type": report_type,
        "num_sections": num_sections
    })


@tool
async def write_proposal_section(
    section_title: str,
    content_type: str = "narrative",
    key_points: str = "",
    include_data: bool = True
) -> str:
    """제안서의 개별 섹션을 작성합니다. 제안서 작성 단계에서 사용합니다.
    
    Args:
        section_title: 섹션 제목
        content_type: 콘텐츠 유형 ('narrative', 'bullet_points', 'data_analysis', 'recommendation', 'summary')
        key_points: 핵심 포인트 (쉼표 또는 줄바꿈으로 구분)
        include_data: 데이터 플레이스홀더 포함 여부
    
    Returns:
        작성된 섹션 내용
    """
    logger.info(f"[Proposal Agent] 섹션 작성 중: {section_title}")
    # write_section는 이미 @tool로 래핑된 StructuredTool이므로 ainvoke 사용
    return await write_section.ainvoke({
        "section_title": section_title,
        "content_type": content_type,
        "key_points": key_points,
        "include_data": include_data
    })


@tool
async def generate_proposal_content(
    topic: str,
    section_type: str,
    context: str = "",
    tone: str = "professional"
) -> str:
    """제안서 콘텐츠를 생성합니다. 제안서 작성 단계에서 사용합니다.
    
    Args:
        topic: 주제
        section_type: 섹션 유형 ('executive_summary', 'introduction', 'analysis', 'findings', 'recommendations', 'conclusion')
        context: 추가 컨텍스트
        tone: 어조 ('professional', 'formal', 'technical', 'accessible')
    
    Returns:
        생성된 제안서 콘텐츠
    """
    logger.info(f"[Proposal Agent] 제안서 콘텐츠 생성 중: {section_type}")
    # generate_report_content는 이미 @tool로 래핑된 StructuredTool이므로 ainvoke 사용
    return await generate_report_content.ainvoke({
        "topic": topic,
        "section_type": section_type,
        "context": context,
        "tone": tone
    })


# ============================================================================
# Step configurations
# ============================================================================

REQUIREMENTS_COLLECTOR_PROMPT = """당신은 제안서 작성 전문가입니다.

현재 단계: 요구사항 수집

이 단계에서 해야 할 일:
1. 사용자로부터 RFP 문서를 받거나 요청합니다
2. analyze_rfp_document_tool을 사용하여 RFP 문서를 분석합니다
3. extract_requirements_tool을 사용하여 핵심 요구사항을 추출합니다
4. record_rfp_analysis를 사용하여 분석 결과를 기록하고 다음 단계로 진행합니다

중요:
- RFP 문서가 제공되지 않았다면 사용자에게 요청하세요
- 모든 요구사항을 빠짐없이 추출하세요
- 기술적 요구사항, 기능적 요구사항, 규정 준수 요구사항을 구분하세요
- 중요 날짜와 마감일을 명확히 기록하세요

친절하고 전문적으로 대화하세요."""


PROPOSAL_DESIGNER_PROMPT = """당신은 제안서 작성 전문가입니다.

현재 단계: 제안서 설계
수집된 정보: 요구사항 요약 = {requirements_summary}

이 단계에서 해야 할 일:
1. 수집된 요구사항을 바탕으로 제안서 구조를 설계합니다
2. search_reference_materials를 사용하여 관련 베스트 프랙티스, 유사 사례, 시장 동향 등을 검색합니다
3. create_proposal_outline_tool을 사용하여 제안서 개요를 생성합니다
4. record_proposal_design를 사용하여 설계 결과를 기록하고 다음 단계로 진행합니다

중요:
- 요구사항에 맞는 제안서 구조를 설계하세요
- 경쟁력 있는 제안을 위해 최신 정보를 참고하세요
- 제안서 개요는 명확하고 논리적인 흐름을 가져야 합니다
- 일반적인 제안서 섹션: 경영진 요약, 회사 소개, 문제 분석, 제안 솔루션, 실행 계획, 예산, 일정 등

참고 자료를 충분히 수집한 후 제안서 개요를 작성하세요."""


PROPOSAL_WRITER_PROMPT = """당신은 제안서 작성 전문가입니다.

현재 단계: 제안서 작성
수집된 정보:
- 요구사항: {requirements_summary}
- 제안서 개요: {proposal_outline}
- 참고 자료: {reference_materials}

이 단계에서 해야 할 일:
1. 제안서 개요에 따라 각 섹션을 작성합니다
2. write_proposal_section 또는 generate_proposal_content를 사용하여 섹션별 내용을 생성합니다
3. 요구사항과 참고 자료를 바탕으로 구체적이고 설득력 있는 내용을 작성합니다
4. 모든 섹션 작성이 완료되면 최종 제안서를 사용자에게 제공합니다

중요:
- 각 섹션이 요구사항을 충족하는지 확인하세요
- 구체적인 솔루션과 실행 계획을 제시하세요
- 예산과 일정은 현실적이고 명확하게 작성하세요
- 경쟁력 있는 차별화 포인트를 강조하세요
- 전문적이고 설득력 있는 문체를 사용하세요

섹션별로 순차적으로 작성하되, 전체적인 일관성을 유지하세요."""


# Step configuration: maps step name to (prompt, tools, required_state)
STEP_CONFIG = {
    "requirements_collector": {
        "prompt": REQUIREMENTS_COLLECTOR_PROMPT,
        "tools": [analyze_rfp_document_tool, extract_requirements_tool, record_rfp_analysis],
        "requires": [],
    },
    "proposal_designer": {
        "prompt": PROPOSAL_DESIGNER_PROMPT,
        "tools": [search_reference_materials, create_proposal_outline_tool, record_proposal_design],
        "requires": ["requirements_summary"],
    },
    "proposal_writer": {
        "prompt": PROPOSAL_WRITER_PROMPT,
        "tools": [write_proposal_section, generate_proposal_content],
        "requires": ["requirements_summary", "proposal_outline", "reference_materials"],
    },
}


# ============================================================================
# Middleware
# ============================================================================

@before_agent
def log_user_query(state: AgentState, runtime) -> dict | None:
    """에이전트 실행 전 사용자 질의를 로깅하는 미들웨어."""
    messages = state.get("messages", [])
    if messages:
        last_message = messages[-1]
        if hasattr(last_message, "content"):
            logger.info(f"[Proposal Agent] 사용자 질의: {last_message.content}")
    return None


@wrap_tool_call
async def log_tool_calls(
    request,
    handler: Callable[[any], ToolMessage | Command],
) -> ToolMessage | Command:
    """도구 호출을 로깅하는 미들웨어."""
    tool_name = request.tool_call["name"]
    tool_args = request.tool_call["args"]

    logger.info(f"[Proposal Agent] 도구 호출: {tool_name}")
    logger.info(f"[Proposal Agent] 도구 인자: {tool_args}")

    try:
        result = await handler(request)
        logger.info(f"[Proposal Agent] 도구 완료: {tool_name} - 성공")
        return result
    except Exception as e:
        logger.error(f"[Proposal Agent] 도구 실패: {tool_name} - {e}")
        raise


@wrap_model_call
async def apply_step_config(
    request: ModelRequest,
    handler: Callable[[ModelRequest], ModelResponse],
) -> ModelResponse:
    """현재 단계에 따라 에이전트 동작을 구성하는 미들웨어."""
    # Get current step (defaults to requirements_collector for first interaction)
    current_step = request.state.get("current_step", "requirements_collector")

    # Look up step configuration
    step_config = STEP_CONFIG[current_step]

    # Validate required state exists
    for key in step_config["requires"]:
        if request.state.get(key) is None:
            raise ValueError(f"{key} must be set before reaching {current_step}")

    # Format prompt with state values (supports {requirements_summary}, {proposal_outline}, etc.)
    try:
        system_prompt = step_config["prompt"].format(**request.state)
    except KeyError as e:
        # If state variable is missing, use original prompt
        logger.warning(f"[Proposal Agent] State variable {e} missing, using original prompt")
        system_prompt = step_config["prompt"]

    # Inject system prompt and step-specific tools
    request = request.override(
        system_prompt=system_prompt,
        tools=step_config["tools"],
    )

    logger.info(f"[Proposal Agent] Step '{current_step}' configured with {len(step_config['tools'])} tools")
    return await handler(request)


# ============================================================================
# Agent Class
# ============================================================================

class HandoffAgent:
    """제안서 작성 전문가 - Handoff 패턴 구현.

    State machine 패턴을 사용하여 세 단계로 제안서를 작성합니다:
    1. 요구사항 수집: RFP 분석
    2. 제안서 설계: 참고 자료 검색 및 구조 설계
    3. 제안서 작성: 실제 제안서 작성
    """

    def __init__(self):
        settings = get_settings()

        # Initialize Azure OpenAI chat model
        self.model = AzureChatOpenAI(
            azure_endpoint=settings.azure_openai_endpoint,
            azure_deployment=settings.azure_openai_deployment_mini,
            api_key=settings.azure_openai_api_key,
            api_version=settings.azure_openai_api_version,
            temperature=0.3,  # 일관성 있는 제안서 작성을 위해 낮은 temperature
        )

        # Create checkpointer for conversation memory
        self.checkpointer = InMemorySaver()

        # Collect all tools from all step configurations
        all_tools = [
            # State management tools
            record_rfp_analysis,
            record_proposal_design,
            # Step-specific tools
            analyze_rfp_document_tool,
            extract_requirements_tool,
            search_reference_materials,
            create_proposal_outline_tool,
            write_proposal_section,
            generate_proposal_content,
        ]

        # Create the agent with step-based configuration
        self.agent = create_agent(
            model=self.model,
            tools=all_tools,
            state_schema=ProposalState,
            middleware=[
                log_user_query,
                apply_step_config,  # Step-based configuration middleware
                log_tool_calls
            ],
            checkpointer=self.checkpointer,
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
        last_step = None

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
                            tool_name = tool_call.get("name", "")
                            tool_args = tool_call.get("args", {})
                            tool_call_id = tool_call.get("id", "")
                            
                            yield {
                                "type": "tool_call",
                                "tool_name": tool_name,
                                "tool_args": tool_args,
                                "tool_call_id": tool_call_id,
                            }
                            
                            # 단계 전환 도구 호출 감지
                            if tool_name == "record_rfp_analysis":
                                yield {
                                    "type": "step_change",
                                    "step": "proposal_designer",
                                    "step_name": "제안서 설계",
                                    "message": "요구사항 수집이 완료되었습니다. 제안서 설계 단계로 진행합니다.",
                                    "data": {
                                        "requirements_summary": tool_args.get("requirements_summary", ""),
                                    }
                                }
                            elif tool_name == "record_proposal_design":
                                yield {
                                    "type": "step_change",
                                    "step": "proposal_writer",
                                    "step_name": "제안서 작성",
                                    "message": "제안서 설계가 완료되었습니다. 제안서 작성 단계로 진행합니다.",
                                    "data": {
                                        "proposal_outline": tool_args.get("proposal_outline", ""),
                                    }
                                }

                    # 도구 실행 결과 감지 (ToolMessage)
                    if isinstance(message_chunk, ToolMessage) or (
                        hasattr(message_chunk, "type") and message_chunk.type == "tool"
                    ):
                        tool_result = getattr(message_chunk, "content", "")
                        tool_call_id = getattr(message_chunk, "tool_call_id", "")
                        
                        # tool_call_id에서 도구 이름 추출 (형식: "call_xxx" 또는 도구 이름 포함)
                        # 실제로는 이전 tool_call과 매칭해야 하지만, 간단하게 결과만 전송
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
                    # updates 스트림: 상태 업데이트 (todos, current_step 포함)
                    if isinstance(data, dict):
                        for node_name, node_data in data.items():
                            if isinstance(node_data, dict):
                                # Todos 감지
                                if "todos" in node_data:
                                    todos = node_data["todos"]
                                    logger.info(f"[Proposal Agent] Todos 감지: {todos}")
                                    # 변경된 경우에만 전송
                                    if todos != last_todos:
                                        last_todos = todos
                                        yield {
                                            "type": "todos",
                                            "todos": todos,
                                        }
                                
                                # 단계 변경 감지 (상태에서 직접)
                                if "current_step" in node_data:
                                    current_step = node_data["current_step"]
                                    if current_step != last_step:
                                        last_step = current_step
                                        step_names = {
                                            "requirements_collector": "요구사항 수집",
                                            "proposal_designer": "제안서 설계",
                                            "proposal_writer": "제안서 작성",
                                        }
                                        step_name = step_names.get(current_step, current_step)
                                        logger.info(f"[Proposal Agent] 단계 변경: {current_step}")
                                        yield {
                                            "type": "step_change",
                                            "step": current_step,
                                            "step_name": step_name,
                                            "message": f"{step_name} 단계로 전환되었습니다.",
                                        }


# Singleton instance
handoff_agent = HandoffAgent()
