"""
推送设备Token数据模型
存储移动端设备的FCM/APNs Token信息
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum, UniqueConstraint
from datetime import datetime
from app.models.base import Base


class PushToken(Base):
    """推送设备令牌表"""
    __tablename__ = 'push_tokens'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=False, comment='用户ID', index=True)
    platform = Column(String(16), nullable=False, comment='平台 (ios/android)')
    token = Column(String(512), nullable=False, comment='FCM/APNs设备Token')
    device_id = Column(String(128), nullable=True, default='', comment='设备唯一标识', index=True)
    device_model = Column(String(64), nullable=True, default='', comment='设备型号')
    os_version = Column(String(32), nullable=True, default='', comment='系统版本')
    app_version = Column(String(16), nullable=True, default='', comment='App版本号')
    is_active = Column(Boolean, nullable=True, default=True, comment='是否有效', index=True)
    last_active_time = Column(DateTime, nullable=True, default=datetime.now, comment='最后活跃时间')
    created_at = Column(DateTime, nullable=True, default=datetime.now, comment='创建时间')
    updated_at = Column(DateTime, nullable=True, default=datetime.now, onupdate=datetime.now, comment='更新时间')
    
    # 联合唯一约束：同一用户同一设备只能有一个活跃Token
    __table_args__ = (
        UniqueConstraint('user_id', 'device_id', name='uk_push_token_user_device'),
    )
    
    def __repr__(self):
        return f"<PushToken(id={self.id}, user_id={self.user_id}, platform={self.platform}, device_id={self.device_id})>"
