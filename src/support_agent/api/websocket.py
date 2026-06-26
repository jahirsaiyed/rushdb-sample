"""WebSocket handler for real-time chat."""

import json
from datetime import datetime
from uuid import uuid4

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from langchain_core.messages import HumanMessage
import jwt

from support_agent.config import get_settings

router = APIRouter()

_ws_sessions: dict[str, dict] = {}


def _verify_ws_token(token: str) -> dict | None:
    try:
        return jwt.decode(token, get_settings().jwt_secret, algorithms=["HS256"])
    except jwt.InvalidTokenError:
        return None


@router.websocket("/ws/v1/conversations/{conv_id}")
async def websocket_chat(websocket: WebSocket, conv_id: str, token: str = ""):
    auth = _verify_ws_token(token)
    if not auth:
        await websocket.close(code=4001, reason="Invalid token")
        return

    await websocket.accept()

    _ws_sessions[conv_id] = {
        "customer_id": auth.get("sub", ""),
        "messages": [],
        "started_at": datetime.utcnow().isoformat(),
    }

    try:
        while True:
            data = await websocket.receive_text()
            try:
                msg = json.loads(data)
            except json.JSONDecodeError:
                await websocket.send_json({"type": "error", "message": "Invalid JSON"})
                continue

            if msg.get("type") != "message":
                continue

            content = msg.get("content", "")
            _ws_sessions[conv_id]["messages"].append({"role": "user", "content": content})

            # Send typing indicator
            await websocket.send_json({"type": "typing", "agent": "supervisor"})

            # Run agent
            from support_agent.agents.supervisor import build_supervisor_graph
            graph = build_supervisor_graph()
            result = graph.invoke({
                "messages": [HumanMessage(content=content)],
                "customer_id": auth.get("sub", ""),
                "memory_context": {},
                "intent": "",
                "routed_to": "",
                "resolution": {},
                "conversation_id": conv_id,
                "channel": "websocket",
            })

            routed_to = result.get("routed_to", "supervisor")
            await websocket.send_json({"type": "typing", "agent": routed_to})

            ai_messages = [m for m in result.get("messages", []) if hasattr(m, "type") and m.type == "ai"]
            response_text = ai_messages[-1].content if ai_messages else "Sorry, I couldn't process that."

            # Send response as chunks for streaming feel
            words = response_text.split()
            chunk_size = 5
            for i in range(0, len(words), chunk_size):
                chunk = " ".join(words[i:i + chunk_size])
                await websocket.send_json({"type": "chunk", "content": chunk})

            msg_id = uuid4().hex[:16]
            await websocket.send_json({
                "type": "done",
                "message_id": msg_id,
                "metadata": {"agent": routed_to, "intent": result.get("intent", "")},
            })

            _ws_sessions[conv_id]["messages"].append({"role": "assistant", "content": response_text})

    except WebSocketDisconnect:
        _ws_sessions.pop(conv_id, None)
