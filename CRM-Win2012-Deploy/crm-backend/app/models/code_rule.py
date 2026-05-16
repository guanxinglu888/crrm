"""
编码规则配置表
支持自定义各种业务编码的生成规则
"""

from datetime import datetime
from sqlalchemy import Column, BigInteger, String, Integer, Text, DateTime, Boolean
from app.models import BaseMixin
from app.core.database import Base


class CodeRuleConfig(BaseMixin, Base):
    """编码规则配置表"""
    __tablename__ = "code_rule_config"

    business_type = Column(String(50), unique=True, nullable=False, comment="业务类型 customer/opportunity/quotation/contract/delivery/follow_up/renewal/reminder/invoice")
    rule_name = Column(String(100), comment="规则名称")
    prefix = Column(String(20), comment="前缀，如: C/CU/O/Q/D/F/R/I")
    date_format = Column(String(50), default="YYYYMMDD", comment="日期格式: YYYYMMDD/YYYYMM/YYYYMMDDHH")
    sequence_length = Column(Integer, default=4, comment="流水号长度: 4=0001-9999, 6=000001-999999")
    suffix = Column(String(50), comment="后缀，可为空或指定")
    separator = Column(String(10), default="", comment="分隔符，如: - 或空")
    reset_type = Column(String(20), default="yearly", comment="重置周期: yearly/yearly/quarterly/monthly/daily/never")
    last_reset_date = Column(String(20), comment="上次重置日期")
    is_enabled = Column(Integer, default=1, comment="是否启用: 0-禁用 1-启用")
    is_default = Column(Integer, default=1, comment="是否默认规则: 0-否 1-是")
    description = Column(String(500), comment="规则说明")

    def to_dict(self):
        return {
            "id": self.id,
            "business_type": self.business_type,
            "rule_name": self.rule_name,
            "prefix": self.prefix,
            "date_format": self.date_format,
            "sequence_length": self.sequence_length,
            "suffix": self.suffix,
            "separator": self.separator,
            "reset_type": self.reset_type,
            "is_enabled": self.is_enabled,
            "is_default": self.is_default,
            "description": self.description
        }


class CodeSequence(BaseMixin, Base):
    """编码序号表 - 记录每个业务类型的当前序号"""
    __tablename__ = "code_sequence"

    business_type = Column(String(50), unique=True, nullable=False, comment="业务类型")
    current_sequence = Column(BigInteger, default=0, comment="当前序号")
    year = Column(Integer, comment="所属年份")
    month = Column(Integer, comment="所属月份")
    quarter = Column(Integer, comment="所属季度")
    last_code = Column(String(100), comment="最后生成的编码")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")

    def to_dict(self):
        return {
            "id": self.id,
            "business_type": self.business_type,
            "current_sequence": self.current_sequence,
            "year": self.year,
            "month": self.month,
            "quarter": self.quarter,
            "last_code": self.last_code
        }


DEFAULT_CODE_RULES = [
    {
        "business_type": "customer",
        "rule_name": "客户编码规则",
        "prefix": "CU",
        "date_format": "YYYYMMDD",
        "sequence_length": 4,
        "separator": "",
        "reset_type": "yearly",
        "is_default": True,
        "description": "格式: CU202605090001"
    },
    {
        "business_type": "opportunity",
        "rule_name": "商机编码规则",
        "prefix": "O",
        "date_format": "YYYYMMDD",
        "sequence_length": 4,
        "separator": "",
        "reset_type": "yearly",
        "is_default": True,
        "description": "格式: O202605090001"
    },
    {
        "business_type": "quotation",
        "rule_name": "报价单编码规则",
        "prefix": "Q",
        "date_format": "YYYYMMDD",
        "sequence_length": 4,
        "separator": "",
        "reset_type": "yearly",
        "is_default": True,
        "description": "格式: Q202605090001"
    },
    {
        "business_type": "contract",
        "rule_name": "合同编码规则",
        "prefix": "C",
        "date_format": "YYYYMMDD",
        "sequence_length": 4,
        "separator": "",
        "reset_type": "yearly",
        "is_default": True,
        "description": "格式: C202605090001"
    },
    {
        "business_type": "delivery",
        "rule_name": "交付计划编码规则",
        "prefix": "D",
        "date_format": "YYYYMMDD",
        "sequence_length": 4,
        "separator": "",
        "reset_type": "yearly",
        "is_default": True,
        "description": "格式: D202605090001"
    },
    {
        "business_type": "follow_up",
        "rule_name": "回访记录编码规则",
        "prefix": "F",
        "date_format": "YYYYMMDD",
        "sequence_length": 4,
        "separator": "",
        "reset_type": "yearly",
        "is_default": True,
        "description": "格式: F202605090001"
    },
    {
        "business_type": "renewal",
        "rule_name": "续费记录编码规则",
        "prefix": "R",
        "date_format": "YYYYMMDD",
        "sequence_length": 4,
        "separator": "",
        "reset_type": "yearly",
        "is_default": True,
        "description": "格式: R202605090001"
    },
    {
        "business_type": "reminder",
        "rule_name": "日程提醒编码规则",
        "prefix": "RM",
        "date_format": "YYYYMMDD",
        "sequence_length": 4,
        "separator": "",
        "reset_type": "yearly",
        "is_default": True,
        "description": "格式: RM202605090001"
    },
    {
        "business_type": "invoice",
        "rule_name": "发票编码规则",
        "prefix": "INV",
        "date_format": "YYYYMMDD",
        "sequence_length": 4,
        "separator": "",
        "reset_type": "yearly",
        "is_default": True,
        "description": "格式: INV202605090001"
    },
    {
        "business_type": "payment",
        "rule_name": "回款记录编码规则",
        "prefix": "P",
        "date_format": "YYYYMMDD",
        "sequence_length": 4,
        "separator": "",
        "reset_type": "yearly",
        "is_default": True,
        "description": "格式: P202605090001"
    },
]
