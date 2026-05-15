"""
Firebase Cloud Messaging (FCM) 推送通知服务
用于向移动端设备发送推送通知
"""

import json
import requests
from typing import Optional, Dict, List
from datetime import datetime

from app.core.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class FCMService:
    """FCM 推送通知服务"""

    # FCM API 端点
    FCM_URL = "https://fcm.googleapis.com/fcm/send"

    def __init__(self):
        self.server_key = getattr(settings, 'FCM_SERVER_KEY', None)
        if not self.server_key:
            logger.warning("FCM_SERVER_KEY 未配置，推送通知功能将不可用")

    def _get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        return {
            "Authorization": f"key={self.server_key}",
            "Content-Type": "application/json"
        }

    async def send_to_device(
        self,
        device_token: str,
        title: str,
        body: str,
        data: Optional[Dict] = None,
        notification_type: str = "info"
    ) -> Dict:
        """
        向单个设备发送推送通知

        Args:
            device_token: 设备 FCM Token
            title: 通知标题
            body: 通知内容
            data: 附加数据
            notification_type: 通知类型 (info/warning/success/error)
        """
        if not self.server_key:
            return {"code": 500, "message": "FCM 未配置"}

        payload = {
            "to": device_token,
            "notification": {
                "title": title,
                "body": body,
                "sound": "default",
                "badge": "1",
                "click_action": "FLUTTER_NOTIFICATION_CLICK",
            },
            "data": {
                "type": notification_type,
                "timestamp": datetime.now().isoformat(),
                **(data or {})
            },
            "android": {
                "priority": "high",
                "notification": {
                    "channel_id": "crm_notifications",
                    "sound": "default",
                    "default_vibrate_timings": True
                }
            },
            "apns": {
                "payload": {
                    "aps": {
                        "sound": "default",
                        "badge": 1
                    }
                }
            }
        }

        try:
            response = requests.post(
                self.FCM_URL,
                headers=self._get_headers(),
                json=payload,
                timeout=10
            )

            result = response.json()

            if result.get('success', 0) > 0:
                logger.info(f"推送通知发送成功: {title} → {device_token[:20]}...")
                return {"code": 200, "message": "推送通知发送成功", "data": {"message_id": result.get('results', [{}])[0].get('message_id')}}
            else:
                error = result.get('results', [{}])[0].get('error', '未知错误')
                logger.error(f"推送通知发送失败: {error}")
                return {"code": 500, "message": "推送通知发送失败，请稍后重试"}

        except Exception as e:
            logger.error(f"推送通知异常: {str(e)}")
            return {"code": 500, "message": "推送通知发送异常，请稍后重试"}

    async def send_to_devices(
        self,
        device_tokens: List[str],
        title: str,
        body: str,
        data: Optional[Dict] = None,
        notification_type: str = "info"
    ) -> Dict:
        """
        向多个设备批量发送推送通知

        Args:
            device_tokens: 设备 FCM Token 列表
            title: 通知标题
            body: 通知内容
            data: 附加数据
            notification_type: 通知类型
        """
        if not self.server_key:
            return {"code": 500, "message": "FCM 未配置"}

        if not device_tokens:
            return {"code": 400, "message": "设备列表为空"}

        # FCM 单次最多支持 1000 个设备
        chunks = [device_tokens[i:i + 1000] for i in range(0, len(device_tokens), 1000)]

        results = {
            "success_count": 0,
            "failure_count": 0,
            "errors": []
        }

        for chunk in chunks:
            payload = {
                "registration_ids": chunk,
                "notification": {
                    "title": title,
                    "body": body,
                    "sound": "default",
                },
                "data": {
                    "type": notification_type,
                    **(data or {})
                }
            }

            try:
                response = requests.post(
                    self.FCM_URL,
                    headers=self._get_headers(),
                    json=payload,
                    timeout=15
                )

                result = response.json()
                results["success_count"] += result.get('success', 0)
                results["failure_count"] += result.get('failure', 0)

                # 收集错误信息
                for i, r in enumerate(result.get('results', [])):
                    if 'error' in r:
                        results["errors"].append({
                            "token_index": i,
                            "error": r['error']
                        })

            except Exception as e:
                logger.error(f"批量推送异常: {str(e)}")
                results["errors"].append({"error": str(e)})

        return {
            "code": 200 if results["failure_count"] == 0 else 500,
            "message": "批量推送完成" if results["failure_count"] == 0 else "部分推送失败",
            "data": results
        }

    async def send_to_topic(
        self,
        topic: str,
        title: str,
        body: str,
        data: Optional[Dict] = None
    ) -> Dict:
        """
        向主题（Topic）发送推送通知

        Args:
            topic: 主题名称（如：all_users, sales_team）
            title: 通知标题
            body: 通知内容
            data: 附加数据
        """
        if not self.server_key:
            return {"code": 500, "message": "FCM 未配置"}

        payload = {
            "to": f"/topics/{topic}",
            "notification": {
                "title": title,
                "body": body,
                "sound": "default",
            },
            "data": data or {}
        }

        try:
            response = requests.post(
                self.FCM_URL,
                headers=self._get_headers(),
                json=payload,
                timeout=10
            )

            result = response.json()
            return {"code": 200 if result.get('success', 0) > 0 else 500, "message": "主题推送完成", "data": result}

        except Exception as e:
            logger.error(f"主题推送异常: {str(e)}")
            return {"code": 500, "message": "主题推送异常，请稍后重试"}

    async def send_approval_notification(self, user_device_token: str, approval_data: Dict):
        """发送审批相关通知"""
        await self.send_to_device(
            device_token=user_device_token,
            title="📋 审批通知",
            body=f"您有一个新的{approval_data.get('type', '审批')}待处理",
            data={
                "related_type": "approval",
                "related_id": approval_data.get('id'),
                "action": "view_approval"
            },
            notification_type="workflow"
        )

    async def send_task_reminder(self, user_device_token: str, task_data: Dict):
        """发送任务提醒通知"""
        await self.send_to_device(
            device_token=user_device_token,
            title="⏰ 任务提醒",
            body=f"任务「{task_data.get('title', '')}」即将到期",
            data={
                "related_type": "task",
                "related_id": task_data.get('id'),
                "action": "view_task"
            },
            notification_type="reminder"
        )

    async def send_renewal_reminder(self, user_device_token: str, renewal_data: Dict):
        """发送续费提醒通知"""
        days_left = renewal_data.get('days_left', 0)
        await self.send_to_device(
            device_token=user_device_token,
            title="🔄 续费提醒",
            body=f"客户「{renewal_data.get('customer_name', '')}」将在 {days_left} 天后续费到期",
            data={
                "related_type": "renewal",
                "related_id": renewal_data.get('id'),
                "action": "view_renewal"
            },
            notification_type="reminder"
        )


# 全局实例
fcm_service = FCMService()
