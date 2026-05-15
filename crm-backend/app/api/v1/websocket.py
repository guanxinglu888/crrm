"""
WebSocket 通知模块
提供实时通知推送功能
"""
import json
import logging
from typing import Dict, Set
from datetime import datetime

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token, create_access_token
from app.models import User

logger = logging.getLogger(__name__)

router = APIRouter(tags=["websocket"])


class ConnectionManager:
    """WebSocket 连接管理器"""

    def __init__(self):
        self.active_connections: Dict[int, Set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, user_id: int):
        """注册 WebSocket 连接到管理器（由端点函数负责 accept）"""
        if user_id not in self.active_connections:
            self.active_connections[user_id] = set()
        self.active_connections[user_id].add(websocket)
        logger.info(f"[WebSocket] 用户 {user_id} 已连接 (共 {len(self.active_connections[user_id])} 个连接)")

    async def disconnect(self, websocket: WebSocket, user_id: int):
        """断开 WebSocket 连接"""
        if user_id in self.active_connections:
            self.active_connections[user_id].discard(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
            logger.info(f"[WebSocket] 用户 {user_id} 已断开")

    async def send_personal_message(self, message: dict, user_id: int):
        """向指定用户发送消息"""
        if user_id in self.active_connections:
            disconnected = set()
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    logger.warning(f"[WebSocket] 发送消息失败: {e}")
                    disconnected.add(connection)
            for conn in disconnected:
                self.active_connections[user_id].discard(conn)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]

    async def broadcast(self, message: dict):
        """广播消息给所有用户"""
        for user_id in list(self.active_connections.keys()):
            await self.send_personal_message(message, user_id)


manager = ConnectionManager()


@router.websocket("/ws/notifications")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str = Query(..., description="JWT令牌"),
):
    """WebSocket 通知端点"""
    user_id = None

    try:
        await websocket.accept()

        # 手动验证 token，避免抛出 HTTPException 导致 WebSocket 握手失败
        from app.core.security import decode_access_token
        try:
            payload = decode_access_token(token)
            user_id = int(payload.get("sub"))
        except Exception as e:
            await websocket.send_json({"type": "error", "message": "认证失败: 无效的令牌"})
            await websocket.close(code=1008, reason="认证失败")
            return

        await manager.connect(websocket, user_id)

        while True:
            data = await websocket.receive_text()
            try:
                message = json.loads(data)
                msg_type = message.get("type", "")

                if msg_type == "ping":
                    await websocket.send_json({"type": "pong", "timestamp": datetime.now().isoformat()})
                elif msg_type == "mark_read":
                    notification_id = message.get("notification_id")
                    if notification_id:
                        await websocket.send_json({
                            "type": "notification_read",
                            "notification_id": notification_id,
                            "timestamp": datetime.now().isoformat()
                        })
            except json.JSONDecodeError:
                logger.warning(f"[WebSocket] 收到无效JSON: {data[:100]}")

    except WebSocketDisconnect:
        if user_id:
            await manager.disconnect(websocket, user_id)
    except Exception as e:
        logger.error(f"[WebSocket] 连接异常: {e}")
        if user_id:
            await manager.disconnect(websocket, user_id)


@router.post("/ws/notify/{user_id}")
def send_notification_to_user(
    user_id: int,
    notification: dict,
    db: Session = Depends(get_db),
):
    """通过 HTTP 向指定用户发送 WebSocket 通知"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {"code": 404, "message": "用户不存在"}

    msg = {
        "type": "notification",
        "data": notification,
        "timestamp": datetime.now().isoformat()
    }
    import asyncio
    asyncio.create_task(manager.send_personal_message(msg, user_id))

    return {"code": 200, "message": "通知已发送"}
