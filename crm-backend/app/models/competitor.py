from sqlalchemy import Column, BigInteger, String, Integer, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.base import BaseMixin


class Competitor(BaseMixin, Base):
    __tablename__ = "competitor"

    name = Column(String(200), nullable=False, comment="竞品名称")
    company = Column(String(200), comment="所属公司")
    website = Column(String(200), comment="官网")
    description = Column(Text, comment="产品描述")
    category = Column(String(100), comment="分类")
    target_market = Column(String(200), comment="目标市场")
    pricing = Column(String(200), comment="定价策略")
    strengths = Column(Text, comment="优势")
    weaknesses = Column(Text, comment="劣势")
    market_share = Column(String(50), comment="市场份额")
    status = Column(String(20), default="active", comment="状态 active/inactive")

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class OpportunityCompetitor(BaseMixin, Base):
    __tablename__ = "opportunity_competitor"

    opportunity_id = Column(BigInteger, ForeignKey("opportunity.id"), nullable=False, index=True, comment="商机ID")
    competitor_name = Column(String(200), comment="竞品名称")
    competitor_id = Column(BigInteger, ForeignKey("competitor.id"), comment="竞品ID")
    advantage = Column(Text, comment="我方优势")
    disadvantage = Column(Text, comment="我方劣势")
    strategy = Column(Text, comment="应对策略")
    win_probability = Column(Integer, comment="赢单概率影响(%)")
    price_level = Column(String(20), comment="价格水平 higher/equal/lower")
    market_position = Column(String(100), comment="市场定位")

    opportunity = relationship("Opportunity", foreign_keys=[opportunity_id])
    competitor = relationship("Competitor", foreign_keys=[competitor_id])

    def to_dict(self):
        result = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if hasattr(self, 'competitor') and self.competitor:
            result['competitor_info'] = self.competitor.to_dict()
        return result
