from datetime import datetime
from sqlalchemy import Column, Integer, DateTime


class BaseMixin:
    """基础模型混入"""
    id = Column(Integer, primary_key=True, autoincrement=True)
    create_time = Column(DateTime, default=datetime.now, comment="创建时间")
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")
