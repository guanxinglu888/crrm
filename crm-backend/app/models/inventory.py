from sqlalchemy import Column, BigInteger, Integer, DECIMAL, String
from app.core.database import Base
from app.models.base import BaseMixin


class ProductInventory(BaseMixin, Base):
    __tablename__ = "product_inventory"

    product_id = Column(BigInteger, index=True, nullable=False, comment="产品ID")
    warehouse = Column(String(100), comment="仓库")
    location = Column(String(100), comment="库位")
    quantity = Column(Integer, default=0, comment="库存数量")
    available_quantity = Column(Integer, default=0, comment="可用数量")
    reserved_quantity = Column(Integer, default=0, comment="预留数量")
    safety_stock = Column(Integer, default=0, comment="安全库存")
    unit_cost = Column(DECIMAL(10, 2), comment="单位成本")
    total_value = Column(DECIMAL(15, 2), comment="库存价值")

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}
