from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
import httpx

from app.core.database import get_db
from app.core.security import get_current_user

router = APIRouter(prefix="/api/integration", tags=["系统集成"])


@router.post("/sms/send", response_model=dict)
def send_sms(
    sms_data: dict,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """发送短信通知"""
    phone = sms_data.get("phone")
    message = sms_data.get("message")
    
    if not phone or not message:
        raise HTTPException(status_code=400, detail="手机号和消息内容不能为空")
    
    # 这里使用模拟的短信API,实际项目中需要替换为真实的短信服务提供商API
    # 例如: 阿里云短信、腾讯云短信等
    
    try:
        # 模拟发送
        response = {
            "code": "OK",
            "msg": "短信发送成功",
            "phone": phone,
            "content": message
        }
        
        # 记录发送日志
        from app.models import NotificationLog
        log = NotificationLog(
            type="sms",
            target=phone,
            content=message,
            status=1,
            user_id=current_user["id"]
        )
        db.add(log)
        db.commit()
        
        return {"code": 200, "message": "短信发送成功", "data": response}
    except Exception as e:
        return {"code": 500, "message": f"短信发送失败: {str(e)}"}


@router.post("/email/send", response_model=dict)
def send_email(
    email_data: dict,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """发送邮件通知"""
    to_email = email_data.get("to")
    subject = email_data.get("subject")
    content = email_data.get("content")
    
    if not to_email or not subject:
        raise HTTPException(status_code=400, detail="收件人和主题不能为空")
    
    # 这里使用模拟的邮件发送,实际项目中需要使用SMTP或邮件服务提供商API
    try:
        response = {
            "to": to_email,
            "subject": subject,
            "content": content
        }
        
        # 记录发送日志
        from app.models import NotificationLog
        log = NotificationLog(
            type="email",
            target=to_email,
            content=content,
            status=1,
            user_id=current_user["id"]
        )
        db.add(log)
        db.commit()
        
        return {"code": 200, "message": "邮件发送成功", "data": response}
    except Exception as e:
        return {"code": 500, "message": f"邮件发送失败: {str(e)}"}


@router.post("/wechat/send", response_model=dict)
def send_wechat_message(
    wechat_data: dict,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """发送企业微信通知"""
    user_id = wechat_data.get("user_id")
    content = wechat_data.get("content")
    
    if not user_id or not content:
        raise HTTPException(status_code=400, detail="用户ID和消息内容不能为空")
    
    # 这里使用模拟的企业微信API,实际项目中需要替换为真实的企业微信API
    try:
        response = {
            "user_id": user_id,
            "content": content
        }
        
        # 记录发送日志
        from app.models import NotificationLog
        log = NotificationLog(
            type="wechat",
            target=user_id,
            content=content,
            status=1,
            user_id=current_user["id"]
        )
        db.add(log)
        db.commit()
        
        return {"code": 200, "message": "企业微信消息发送成功", "data": response}
    except Exception as e:
        return {"code": 500, "message": f"企业微信消息发送失败: {str(e)}"}


@router.get("/notification-logs", response_model=dict)
def get_notification_logs(
    page: int = 1,
    size: int = 20,
    type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取通知日志"""
    from app.models import NotificationLog
    
    query = db.query(NotificationLog)
    if type:
        query = query.filter(NotificationLog.type == type)
    if current_user["role"] == "sales":
        query = query.filter(NotificationLog.user_id == current_user["id"])
    
    total = query.count()
    items = query.order_by(NotificationLog.create_time.desc()).offset((page - 1) * size).limit(size).all()
    
    return {"code": 200, "message": "success", "data": {"total": total, "page": page, "size": size, "items": [item.to_dict() for item in items]}}
