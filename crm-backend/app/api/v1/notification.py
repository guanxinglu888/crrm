"""
消息通知API
支持站内消息、系统通知
"""

from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import User, OperationLog
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/notification", tags=["消息通知"])


class NotificationCreate(BaseModel):
    title: str
    content: str
    notification_type: str = "system"
    target_user_id: Optional[int] = None
    related_type: Optional[str] = None
    related_id: Optional[int] = None


@router.get("/list", summary="获取消息列表")
async def get_notification_list(
    notification_type: Optional[str] = Query(None, description="消息类型: system/workflow/reminder/todo"),
    is_read: Optional[int] = Query(None, description="是否已读: 0-未读 1-已读"),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取当前用户的消息列表"""
    from app.models import Notification

    query = db.query(Notification).filter(Notification.user_id == current_user["id"])

    if notification_type:
        query = query.filter(Notification.notification_type == notification_type)

    if is_read is not None:
        query = query.filter(Notification.is_read == is_read)

    total = query.count()
    notifications = query.order_by(Notification.create_time.desc()).offset((page - 1) * size).limit(size).all()

    unread_count = db.query(Notification).filter(
        Notification.user_id == current_user["id"],
        Notification.is_read == 0
    ).count()

    return {
        "code": 200,
        "message": "success",
        "data": {
            "items": [n.to_dict() for n in notifications],
            "total": total,
            "page": page,
            "size": size,
            "unread_count": unread_count
        }
    }


@router.get("/unread-count", summary="获取未读消息数量")
async def get_unread_count(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取未读消息数量"""
    from app.models import Notification

    count = db.query(Notification).filter(
        Notification.user_id == current_user["id"],
        Notification.is_read == 0
    ).count()

    return {
        "code": 200,
        "message": "success",
        "data": {"count": count}
    }


@router.put("/{notification_id}/read", summary="标记消息为已读")
async def mark_as_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """标记单条消息为已读"""
    from app.models import Notification

    notification = db.query(Notification).filter(
        Notification.id == notification_id,
        Notification.user_id == current_user["id"]
    ).first()

    if not notification:
        raise HTTPException(status_code=404, detail="消息不存在")

    notification.is_read = 1
    notification.read_time = datetime.now()
    db.commit()

    return {"code": 200, "message": "已标记为已读"}


@router.put("/read-all", summary="标记全部消息为已读")
async def mark_all_as_read(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """标记全部消息为已读"""
    from app.models import Notification

    db.query(Notification).filter(
        Notification.user_id == current_user["id"],
        Notification.is_read == 0
    ).update({"is_read": 1, "read_time": datetime.now()})

    db.commit()

    return {"code": 200, "message": "全部消息已标记为已读"}


@router.delete("/{notification_id}", summary="删除消息")
async def delete_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """删除消息"""
    from app.models import Notification

    notification = db.query(Notification).filter(
        Notification.id == notification_id,
        Notification.user_id == current_user["id"]
    ).first()

    if not notification:
        raise HTTPException(status_code=404, detail="消息不存在")

    db.delete(notification)
    db.commit()

    return {"code": 200, "message": "消息已删除"}


@router.post("/send", summary="发送消息")
async def send_notification(
    notification_data: NotificationCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """发送消息（仅管理员）"""
    if current_user["role"] not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="无权限发送消息")

    from app.models import Notification

    target_user_id = notification_data.target_user_id

    if target_user_id:
        notification = Notification(
            user_id=target_user_id,
            title=notification_data.title,
            content=notification_data.content,
            notification_type=notification_data.notification_type,
            related_type=notification_data.related_type,
            related_id=notification_data.related_id,
            is_read=0
        )
        db.add(notification)
    else:
        users = db.query(User).filter(User.status == 1).all()
        for user in users:
            notification = Notification(
                user_id=user.id,
                title=notification_data.title,
                content=notification_data.content,
                notification_type=notification_data.notification_type,
                related_type=notification_data.related_type,
                related_id=notification_data.related_id,
                is_read=0
            )
            db.add(notification)

    db.commit()

    return {
        "code": 200,
        "message": "消息发送成功"
    }


@router.get("/types", summary="获取消息类型列表")
async def get_notification_types(
    current_user: dict = Depends(get_current_user)
):
    """获取消息类型列表"""
    types = [
        {"value": "system", "label": "系统通知", "icon": "InfoFilled", "color": "#909399"},
        {"value": "workflow", "label": "工作流通知", "icon": "SetUp", "color": "#409EFF"},
        {"value": "reminder", "label": "提醒", "icon": "BellFilled", "color": "#E6A23C"},
        {"value": "todo", "label": "待办通知", "icon": "TodoList", "color": "#67C23A"},
        {"value": "success", "label": "成功通知", "icon": "CircleCheckFilled", "color": "#67C23A"},
        {"value": "warning", "label": "警告通知", "icon": "WarningFilled", "color": "#E6A23C"},
        {"value": "error", "label": "错误通知", "icon": "CircleCloseFilled", "color": "#F56C6C"},
    ]

    return {
        "code": 200,
        "message": "success",
        "data": types
    }
