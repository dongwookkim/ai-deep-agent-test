"""
Chat API endpoints with WebSocket streaming support.
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException
from pydantic import BaseModel
import logging

from app.agents import supervisor_agent as agent_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["chat"])


class ChatRequest(BaseModel):
    message: str
    conversation_id: str | None = None


class ChatResponse(BaseModel):
    response: str
    conversation_id: str


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Send a chat message and get a response."""
    try:
        conversation_id = agent_service.get_or_create_conversation(
            request.conversation_id
        )
        response = await agent_service.chat(request.message, conversation_id)
        return ChatResponse(response=response, conversation_id=conversation_id)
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
            conversation_id = data.get("conversation_id")

            if not message.strip():
                await websocket.send_json({
                    "type": "error",
                    "content": "Message cannot be empty"
                })
                continue

            conversation_id = agent_service.get_or_create_conversation(conversation_id)

            # Signal start of response
            await websocket.send_json({
                "type": "start",
                "conversation_id": conversation_id
            })

            try:
                # Stream response chunks
                async for event in agent_service.chat_stream(message, conversation_id):
                    if event["type"] == "tool_call":
                        await websocket.send_json({
                            "type": "tool_call",
                            "tool_name": event["tool_name"],
                            "tool_args": event["tool_args"]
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
    return agent_service.get_conversations()


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """Delete a conversation."""
    success = agent_service.delete_conversation(conversation_id)
    if not success:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"success": True}
