"""
推送通知服务
管理FCM/APNs推送Token的注册、注销和消息发送
"""
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional, List, Dict, Any
import json

# Firebase Cloud Messaging (Python SDK)
try:
    from firebase_admin import messaging as firebase_messaging
    from firebase_admin import credentials, initialize_app
    FIREBASE_AVAILABLE = True
except ImportError:
    FIREBASE_AVAILABLE = False
    print("[Push Service] Firebase Admin SDK 未安装，推送功能将不可用")


def register_device(
    db: Session,
    user_id: int,
    platform: str,
    token: str,
    device_id: str = "",
    device_model: str = "",
    os_version: str = "",
    app_version: str = ""
):
    """
    注册或更新设备推送Token
    
    Args:
        db: 数据库会话
        user_id: 用户ID
        platform: 平台 (ios/android)
        token: FCM/APNs设备Token
        device_id: 设备唯一标识
        device_model: 设备型号
        os_version: 系统版本
        app_version: App版本号
    """
    from app.models.push_token import PushToken
    
    # 查找是否已存在该设备的记录
    existing = db.query(PushToken).filter(
        PushToken.user_id == user_id,
        PushToken.device_id == device_id
    ).first()
    
    if existing:
        # 更新现有记录
        existing.token = token
        existing.platform = platform
        existing.device_model = device_model
        existing.os_version = os_version
        existing.app_version = app_version
        existing.is_active = True
        existing.last_active_time = datetime.now()
    else:
        # 创建新记录
        new_token = PushToken(
            user_id=user_id,
            platform=platform,
            token=token,
            device_id=device_id,
            device_model=device_model,
            os_version=os_version,
            app_version=app_version,
            is_active=True,
            last_active_time=datetime.now()
        )
        db.add(new_token)
    
    db.commit()
    print(f"[Push Service] 设备注册成功: user={user_id}, device={device_id}")


def unregister_device(db: Session, device_id: str) -> bool:
    """
    注销设备（标记为无效）
    
    Returns:
        bool: 是否成功注销
    """
    from app.models.push_token import PushToken
    
    record = db.query(PushToken).filter(PushToken.device_id == device_id).first()
    if record:
        record.is_active = False
        db.commit()
        print(f"[Push Service] 设备注销: {device_id}")
        return True
    
    return False


def send_push_to_user(
    db: Session,
    user_id: int,
    title: str,
    body: str,
    data: Dict[str, Any] = None,
    android_channel_id: str = "default"
) -> Dict[str, Any]:
    """
    向指定用户的所有活跃设备发送推送通知
    
    Args:
        db: 数据库会话
        user_id: 用户ID
        title: 通知标题
        body: 通知内容
        data: 附加数据（点击通知时传递）
        android_channel_id: Android通知渠道ID
        
    Returns:
        dict: 发送结果统计 {success_count, failure_count, errors}
    """
    if not FIREBASE_AVAILABLE:
        return {"success_count": 0, "failure_count": 0, "errors": ["Firebase未配置"]}
    
    from app.models.push_token import PushToken
    
    # 获取用户所有活跃的设备Token
    tokens = db.query(PushToken.token).filter(
        PushToken.user_id == user_id,
        PushToken.is_active == True
    ).all()
    
    token_list = [t[0] for t in tokens]
    
    if not token_list:
        return {"success_count": 0, "failure_count": 0, "errors": ["无活跃设备"]}
    
    return _send_multicast(token_list, title, body, data, android_channel_id)


def send_push_to_users(
    db: Session,
    user_ids: List[int],
    title: str,
    body: str,
    data: Dict[str, Any] = None
) -> Dict[str, Any]:
    """批量向多个用户发送推送通知"""
    from app.models.push_token import PushToken
    
    tokens = db.query(PushToken.token).filter(
        PushToken.user_id.in_(user_ids),
        PushToken.is_active == True
    ).all()
    
    token_list = [t[0] for t in tokens]
    
    if not token_list:
        return {"success_count": 0, "failure_count": 0}
    
    return _send_multicast(token_list, title, body, data)


def _send_multicast(
    tokens: List[str],
    title: str,
    body: str,
    data: Dict[str, Any] = None,
    android_channel_id: str = "default"
) -> Dict[str, Any]:
    """
    内部方法：使用FCM Multicast API发送消息
    
    FCM单次最多支持500个Token，超过需要分批发送
    """
    results = {"success_count": 0, "failure_count": 0, "errors": []}
    
    # 分批处理（每批最多500个）
    batch_size = 500
    for i in range(0, len(tokens), batch_size):
        batch_tokens = tokens[i:i + batch_size]
        
        message = firebase_messaging.MulticastMessage(
            notification=firebase_messaging.Notification(
                title=title,
                body=body,
            ),
            data=data or {},
            tokens=batch_tokens,
            android=firebase_messaging.AndroidConfig(
                priority='high',
                notification=firebase_messaging.AndroidNotification(
                    channel_id=android_channel_id,
                    priority='high',
                    sound='default',
                ),
            ),
            apns=firebase_messaging.APNSConfig(
                payload=firebase_messaging.APNSPayload(
                    aps=firebase_messaging.Aps(
                        sound='default',
                        badge=1,
                    ),
                ),
            ),
        )
        
        try:
            response = firebase_messaging.send_each_for_multicast(message)
            
            results["success_count"] += response.success_count
            results["failure_count"] += response.failure_count
            
            # 记录失败的Token（用于清理无效设备）
            if response.failure_count > 0:
                for idx, result in enumerate(response.responses):
                    if not result.success:
                        error_msg = result.exception.__str__() if result.exception else "Unknown error"
                        results["errors"].append({
                            "token": batch_tokens[idx],
                            "error": error_msg
                        })
                        
        except Exception as e:
            results["errors"].append({"error": str(e)})
    
    total = results["success_count"] + results["failure_count"]
    print(f"[Push Service] 推送完成: 成功={results['success_count']}/{total}")
    
    return results


def send_scheduled_notification(
    db: Session,
    notification_type: str,
    related_id: int,
    scheduled_time: datetime
):
    """
    发送定时推送通知（用于合同到期提醒、跟进提醒等场景）
    
    Args:
        db: 数据库会话
        notification_type: 通知类型 (contract_renewal/followup_reminder/opportunity_alert)
        related_id: 关联的业务记录ID
        scheduled_time: 计划发送时间
    """
    # TODO: 实现定时任务调度（可使用APScheduler或Celery）
    # 这里仅作为接口预留，实际实现需要在Task Scheduler中集成
    pass


def cleanup_inactive_tokens(db: Session, days: int = 30) -> int:
    """
    清理长期不活跃的设备Token（超过N天未活跃）
    
    Returns:
        int: 清理的记录数
    """
    from app.models.push_token import PushToken
    from datetime import timedelta
    
    threshold_date = datetime.now() - timedelta(days=days)
    
    inactive_tokens = db.query(PushToken).filter(
        PushToken.last_active_time < threshold_date,
        PushToken.is_active == True
    ).all()
    
    count = len(inactive_tokens)
    for token_record in inactive_tokens:
        token_record.is_active = False
    
    db.commit()
    
    if count > 0:
        print(f"[Push Service] 清理了 {count} 个长期不活跃的设备Token")
    
    return count
