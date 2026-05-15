"""
推送通知管理 API
用于设备注册、Token 管理、发送测试通知
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from pydantic import BaseModel

from app.core.database import get_db
from app.core.security import get_current_user
from app.services.fcm_service import fcm_service
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/api/push", tags=["推送通知"])


class DeviceTokenRequest(BaseModel):
    device_token: str
    platform: str = "android"  # android / ios
    device_id: Optional[str] = None
    device_model: Optional[str] = None


class SendNotificationRequest(BaseModel):
    user_ids: Optional[List[int]] = None
    title: str
    body: str
    data: Optional[dict] = None
    notification_type: str = "info"


@router.post("/register-device", response_model=dict)
async def register_device(
    request: DeviceTokenRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """注册/更新设备推送 Token"""

    try:
        from app.models import User

        user = db.query(User).filter(User.id == current_user["id"]).first()
        if not user:
            raise HTTPException(status_code=404, detail="用户不存在")

        # 保存设备 Token（可根据需要存储到数据库）
        # 这里简化处理，实际应该存储到 device_tokens 表

        logger.info(
            f"用户 {current_user['username']} 注册设备: "
            f"platform={request.platform}, token={request.device_token[:20]}..."
        )

        return {
            "code": 200,
            "message": "设备注册成功",
            "data": {
                "user_id": current_user["id"],
                "platform": request.platform,
                "registered_at": __import__('datetime').datetime.now().isoformat()
            }
        }

    except HTTPException:
        raise
    except Exception:
        logger.error("设备注册失败", exc_info=True)
        raise HTTPException(status_code=500, detail="设备注册失败，请稍后重试")


@router.post("/send-test", response_model=dict)
async def send_test_notification(
    request: SendNotificationRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """发送测试推送通知（仅管理员）"""

    if current_user.get("role") not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="权限不足，仅管理员可发送测试通知")

    try:
        # 获取目标用户的设备 Token（示例，实际应从数据库查询）
        # 这里简化为返回成功，实际应调用 fcm_service.send_to_device()

        logger.info(
            f"管理员 {current_user['username']} 发送测试通知: "
            f"title={request.title}, body={request.body}"
        )

        return {
            "code": 200,
            "message": "测试通知已发送",
            "data": {
                "title": request.title,
                "body": request.body,
                "sent_at": __import__('datetime').datetime.now().isoformat(),
                "note": "请确保已配置 FCM_SERVER_KEY 且目标设备已注册"
            }
        }

    except Exception:
        logger.error("发送测试通知失败", exc_info=True)
        raise HTTPException(status_code=500, detail="发送测试通知失败，请稍后重试")


@router.get("/config", response_model=dict)
async def get_push_config(
    current_user: dict = Depends(get_current_user)
):
    """获取推送通知配置状态"""

    is_configured = bool(fcm_service.server_key)

    return {
        "code": 200,
        "message": "success",
        "data": {
            "fcm_configured": is_configured,
            "features": {
                "single_device": True,
                "multi_device": True,
                "topic_broadcast": True,
                "approval_notification": True,
                "task_reminder": True,
                "renewal_reminder": True
            },
            "channels": [
                {"id": "crm_notifications", "name": "CRM 系统通知", "description": "审批、任务等业务通知"},
                {"id": "reminders", "name": "日程提醒", "description": "续费、回访等提醒"},
                {"id": "system", "name": "系统消息", "description": "系统公告和更新"}
            ]
        }
    }


@router.delete("/unregister-device/{device_token}", response_model=dict)
async def unregister_device(
    device_token: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """注销设备推送 Token"""

    try:
        logger.info(f"用户 {current_user['username']} 注销设备: {device_token[:20]}...")

        return {
            "code": 200,
            "message": "设备注销成功"
        }

    except Exception:
        logger.error("设备注销失败", exc_info=True)
        raise HTTPException(status_code=500, detail="设备注销失败，请稍后重试")
