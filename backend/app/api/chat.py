"""
Chat API endpoints with WebSocket streaming support.
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException
from pydantic import BaseModel
import logging
import uuid

from app.agents import handoff_agent, supervisor_agent

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["chat"])


def _get_agent(agent_type: str | None):
    """에이전트 타입에 따라 해당 에이전트 인스턴스를 반환.
    
    Args:
        agent_type: 에이전트 타입 (예: "supervisor", "handoff" 등)
                   None이거나 빈 문자열이면 기본값 "supervisor" 사용
    
    Returns:
        에이전트 인스턴스
    
    Raises:
        ValueError: 알 수 없는 에이전트 타입인 경우
    """
    # 기본값 처리
    if not agent_type or agent_type.strip() == "":
        agent_type = "supervisor"
    
    # 에이전트 맵핑
    agent_map = {
        "supervisor": supervisor_agent,
        "handoff": handoff_agent,
    }
    
    agent = agent_map.get(agent_type)
    if agent is None:
        raise ValueError(f"Unknown agent type: {agent_type}. Available types: {list(agent_map.keys())}")
    
    return agent


class ChatRequest(BaseModel):
    message: str
    conversation_id: str | None = None
    agent_type: str | None = None  # "supervisor" 또는 "handoff"


class ChatResponse(BaseModel):
    response: str
    conversation_id: str


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Send a chat message and get a response."""
    try:
        agent = _get_agent(request.agent_type)
        
        # Conversation ID 처리
        if hasattr(agent, "get_or_create_conversation"):
            conversation_id = agent.get_or_create_conversation(request.conversation_id)
        else:
            conversation_id = request.conversation_id or str(uuid.uuid4())
        
        # Chat 메서드 호출
        if hasattr(agent, "chat"):
            response = await agent.chat(request.message, conversation_id)
        else:
            # BaseAgent를 상속한 에이전트들
            response = await agent.ainvoke(request.message)
        
        return ChatResponse(response=response, conversation_id=conversation_id)
    except ValueError as e:
        logger.error(f"Agent type error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.websocket("/chat/stream")
async def chat_stream(websocket: WebSocket):
    """WebSocket endpoint for streaming chat responses."""
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_json()
            message = data.get("message", "")
            agent_type = data.get("agent_type")  # None이거나 빈 문자열일 수 있음
            conversation_id = data.get("conversation_id")

            if not message.strip():
                await websocket.send_json({
                    "type": "error",
                    "content": "Message cannot be empty"
                })
                continue

            # 에이전트 타입에 따라 에이전트 가져오기
            try:
                agent = _get_agent(agent_type)
            except ValueError as e:
                await websocket.send_json({
                    "type": "error",
                    "content": str(e)
                })
                continue

            # Conversation ID 처리
            if hasattr(agent, "get_or_create_conversation"):
                conversation_id = agent.get_or_create_conversation(conversation_id)
            else:
                if not conversation_id:
                    conversation_id = str(uuid.uuid4())

            # Signal start of response
            await websocket.send_json({
                "type": "start",
                "conversation_id": conversation_id,
                "agent_type": agent_type or "supervisor"
            })

            try:
                # Stream response chunks
                # chat_stream 메서드가 있는 에이전트만 스트리밍 지원
                if hasattr(agent, "chat_stream"):
                    stream_generator = agent.chat_stream(message, conversation_id)
                else:
                    # BaseAgent를 상속한 에이전트들은 streaming 미지원
                    await websocket.send_json({
                        "type": "error",
                        "content": f"Agent type '{agent_type or 'supervisor'}' does not support streaming yet"
                    })
                    continue
                
                async for event in stream_generator:
                    if event["type"] == "tool_call":
                        await websocket.send_json({
                            "type": "tool_call",
                            "tool_name": event["tool_name"],
                            "tool_args": event["tool_args"],
                            "tool_call_id": event.get("tool_call_id", "")
                        })
                    elif event["type"] == "tool_result":
                        await websocket.send_json({
                            "type": "tool_result",
                            "result": event.get("result", ""),
                            "tool_call_id": event.get("tool_call_id", "")
                        })
                    elif event["type"] == "content":
                        await websocket.send_json({
                            "type": "chunk",
                            "content": event["content"]
                        })
                    elif event["type"] == "todos":
                        await websocket.send_json({
                            "type": "todos",
                            "todos": event["todos"]
                        })
                    elif event["type"] == "step_change":
                        await websocket.send_json({
                            "type": "step_change",
                            "step": event.get("step"),
                            "step_name": event.get("step_name"),
                            "message": event.get("message"),
                            "data": event.get("data", {})
                        })

                # Signal end of response
                await websocket.send_json({"type": "end"})

            except Exception as e:
                logger.error(f"Stream error: {e}")
                await websocket.send_json({
                    "type": "error",
                    "content": str(e)
                })

    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")


@router.get("/conversations")
async def get_conversations():
    """List all active conversations."""
    return supervisor_agent.get_conversations()


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """Delete a conversation."""
    success = supervisor_agent.delete_conversation(conversation_id)
    if not success:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"success": True}
