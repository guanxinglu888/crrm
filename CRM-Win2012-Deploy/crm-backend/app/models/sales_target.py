from sqlalchemy import Column, BigInteger, String, Integer, DECIMAL, Date, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.base import BaseMixin


class SalesTarget(BaseMixin, Base):
    __tablename__ = "sales_target"

    year = Column(Integer, nullable=False, comment="目标年份")
    month = Column(Integer, comment="目标月份（0表示年度目标）")
    user_id = Column(BigInteger, ForeignKey("user.id"), index=True, comment="销售人员")
    department = Column(String(100), comment="部门")
    target_amount = Column(DECIMAL(15, 2), comment="目标金额")
    target_count = Column(Integer, comment="目标数量")
    target_type = Column(String(50), default="sales", comment="目标类型 sales/contract/customer")

    achieved_amount = Column(DECIMAL(15, 2), default=0, comment="已完成金额")
    achieved_count = Column(Integer, default=0, comment="已完成数量")

    def to_dict(self):
        result = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if hasattr(self, 'user') and self.user:
            result['user_name'] = self.user.real_name or self.user.username
        result['completion_rate'] = float(self.target_amount or 0) and (float(self.achieved_amount or 0) / float(self.target_amount) * 100) or 0
        return result
