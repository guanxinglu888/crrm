"""
系统配置表
支持公司信息、打印配置等系统级配置
"""

from datetime import datetime
from sqlalchemy import Column, BigInteger, String, Text, Integer, DateTime
from app.models.base import BaseMixin
from app.core.database import Base


class SystemConfig(BaseMixin, Base):
    """系统配置表"""
    __tablename__ = "system_config"

    config_key = Column(String(100), unique=True, nullable=False, comment="配置键")
    config_value = Column(Text, comment="配置值")
    config_type = Column(String(50), default="string", comment="配置类型: string/text/number/boolean/json")
    config_name = Column(String(200), comment="配置名称")
    config_group = Column(String(50), default="general", comment="配置分组: company/print/email/sms/other")
    description = Column(String(500), comment="配置描述")
    is_system = Column(Integer, default=0, comment="是否系统配置: 0-否 1-是")
    display_order = Column(Integer, default=0, comment="显示顺序")

    def to_dict(self):
        return {
            "id": self.id,
            "config_key": self.config_key,
            "config_value": self.config_value,
            "config_type": self.config_type,
            "config_name": self.config_name,
            "config_group": self.config_group,
            "description": self.description,
            "is_system": self.is_system,
            "display_order": self.display_order,
            "updated_at": self.update_time.strftime("%Y-%m-%d %H:%M:%S") if self.update_time else None
        }


DEFAULT_SYSTEM_CONFIGS = [
    # 公司信息
    {
        "config_key": "company_name",
        "config_value": "赢识科技有限公司",
        "config_type": "string",
        "config_name": "公司名称",
        "config_group": "company",
        "description": "显示在合同、报价单等文档上的公司名称",
        "is_system": 1,
        "display_order": 1
    },
    {
        "config_key": "company_address",
        "config_value": "北京市朝阳区xxx大厦A座1001室",
        "config_type": "string",
        "config_name": "公司地址",
        "config_group": "company",
        "description": "公司注册地址",
        "is_system": 1,
        "display_order": 2
    },
    {
        "config_key": "company_phone",
        "config_value": "010-12345678",
        "config_type": "string",
        "config_name": "公司电话",
        "config_group": "company",
        "description": "公司联系电话",
        "is_system": 1,
        "display_order": 3
    },
    {
        "config_key": "company_fax",
        "config_value": "010-87654321",
        "config_type": "string",
        "config_name": "公司传真",
        "config_group": "company",
        "description": "公司传真号码",
        "is_system": 1,
        "display_order": 4
    },
    {
        "config_key": "company_email",
        "config_value": "contact@example.com",
        "config_type": "string",
        "config_name": "公司邮箱",
        "config_group": "company",
        "description": "公司邮箱地址",
        "is_system": 1,
        "display_order": 5
    },
    {
        "config_key": "company_website",
        "config_value": "https://www.example.com",
        "config_type": "string",
        "config_name": "公司网站",
        "config_group": "company",
        "description": "公司官方网站",
        "is_system": 1,
        "display_order": 6
    },
    {
        "config_key": "company_bank",
        "config_value": "中国工商银行北京分行",
        "config_type": "string",
        "config_name": "开户银行",
        "config_group": "company",
        "description": "公司银行开户行",
        "is_system": 1,
        "display_order": 7
    },
    {
        "config_key": "company_bank_account",
        "config_value": "6222 xxxx xxxx xxxx",
        "config_type": "string",
        "config_name": "银行账号",
        "config_group": "company",
        "description": "公司银行账号",
        "is_system": 1,
        "display_order": 8
    },
    {
        "config_key": "company_tax_no",
        "config_value": "91110000XXXXXXXXXX",
        "config_type": "string",
        "config_name": "税号",
        "config_group": "company",
        "description": "公司税务登记号",
        "is_system": 1,
        "display_order": 9
    },
    {
        "config_key": "company_logo_url",
        "config_value": "",
        "config_type": "string",
        "config_name": "公司Logo地址",
        "config_group": "company",
        "description": "公司Logo图片URL地址",
        "is_system": 1,
        "display_order": 10
    },
    # 打印配置
    {
        "config_key": "print_default_template",
        "config_value": "standard",
        "config_type": "string",
        "config_name": "默认打印模板",
        "config_group": "print",
        "description": "合同和报价单的默认打印模板样式",
        "is_system": 1,
        "display_order": 1
    },
    {
        "config_key": "print_show_logo",
        "config_value": "true",
        "config_type": "boolean",
        "config_name": "打印显示Logo",
        "config_group": "print",
        "description": "是否在打印文档中显示公司Logo",
        "is_system": 1,
        "display_order": 2
    },
    {
        "config_key": "print_show_bank",
        "config_value": "true",
        "config_type": "boolean",
        "config_name": "打印显示银行信息",
        "config_group": "print",
        "description": "是否在打印文档中显示银行账号信息",
        "is_system": 1,
        "display_order": 3
    },
    {
        "config_key": "contract_intro",
        "config_value": "甲乙双方本着平等自愿、诚实信用的原则，经友好协商，就以下事宜达成一致，特签订本合同。",
        "config_type": "text",
        "config_name": "合同前言",
        "config_group": "print",
        "description": "合同开头默认显示的说明文字",
        "is_system": 1,
        "display_order": 10
    },
    {
        "config_key": "quotation_intro",
        "config_value": "感谢您对我公司的信任，现为您提供以下报价方案，请审阅。",
        "config_type": "text",
        "config_name": "报价单前言",
        "config_group": "print",
        "description": "报价单开头默认显示的说明文字",
        "is_system": 1,
        "display_order": 11
    },
    # 系统配置
    {
        "config_key": "system_name",
        "config_value": "CRM管理系统",
        "config_type": "string",
        "config_name": "系统名称",
        "config_group": "system",
        "description": "系统显示名称",
        "is_system": 1,
        "display_order": 1
    },
]
