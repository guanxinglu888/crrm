"""
客户自定义字段配置模型
支持客户列表的动态字段配置
"""

from datetime import datetime
from sqlalchemy import Column, BigInteger, String, Text, Integer, DateTime, Boolean
from app.models.base import BaseMixin
from app.core.database import Base
import json


class CustomerFieldConfig(BaseMixin, Base):
    """通用字段配置表 - 支持多模块"""
    __tablename__ = "field_config"

    module_type = Column(String(50), default="customer", nullable=False, comment="模块类型: customer/sea_customer/lead/opportunity/quotation/contract/delivery/follow_up/renewal/ticket")
    field_key = Column(String(50), nullable=False, comment="字段标识(英文)")
    field_name = Column(String(100), nullable=False, comment="字段显示名称(中文)")
    field_type = Column(String(20), default="string", comment="字段类型: string/text/number/select/date/boolean")
    field_width = Column(Integer, default=120, comment="列表列宽(px)")
    field_order = Column(Integer, default=0, comment="显示顺序")
    is_visible = Column(Boolean, default=True, comment="是否显示")
    is_required = Column(Boolean, default=False, comment="是否必填(编辑时)")
    is_searchable = Column(Boolean, default=False, comment="是否可搜索")
    is_sortable = Column(Boolean, default=True, comment="是否可排序")
    default_value = Column(String(200), nullable=True, comment="默认值")
    placeholder = Column(String(100), nullable=True, comment="输入占位符")
    options = Column(Text, nullable=True, comment="下拉选项(JSON数组)")
    validation_rule = Column(String(200), nullable=True, comment="验证规则")
    help_text = Column(String(200), nullable=True, comment="字段说明")
    width_class = Column(String(20), default="medium", comment="表单宽度: small/medium/large")
    is_system = Column(Boolean, default=False, comment="是否系统字段(不可删除)")

    def to_dict(self):
        return {
            "id": self.id,
            "field_key": self.field_key,
            "field_name": self.field_name,
            "field_type": self.field_type,
            "field_width": self.field_width,
            "field_order": self.field_order,
            "is_visible": self.is_visible,
            "is_required": self.is_required,
            "is_searchable": self.is_searchable,
            "is_sortable": self.is_sortable,
            "default_value": self.default_value,
            "placeholder": self.placeholder,
            "options": json.loads(self.options) if self.options else [],
            "validation_rule": self.validation_rule,
            "help_text": self.help_text,
            "width_class": self.width_class,
            "is_system": self.is_system,
            "create_time": self.create_time.strftime("%Y-%m-%d %H:%M:%S") if self.create_time else None,
            "update_time": self.update_time.strftime("%Y-%m-%d %H:%M:%S") if self.update_time else None
        }


# 系统默认字段配置 - 与 Customer 模型字段对应
DEFAULT_CUSTOMER_FIELDS = [
    # 基础信息
    {"field_key": "company_name", "field_name": "企业名称", "field_type": "string", "field_width": 250, "field_order": 1, "is_visible": True, "is_required": False, "is_searchable": True, "is_sortable": True, "is_system": True},
    {"field_key": "legal_person", "field_name": "法定代表人", "field_type": "string", "field_width": 150, "field_order": 2, "is_visible": True, "is_required": False, "is_searchable": True, "is_sortable": True, "is_system": True},
    {"field_key": "credit_code", "field_name": "统一社会信用代码", "field_type": "string", "field_width": 220, "field_order": 3, "is_visible": False, "is_required": False, "is_searchable": True, "is_sortable": True, "is_system": True},
    {"field_key": "business_status", "field_name": "经营状态", "field_type": "string", "field_width": 120, "field_order": 4, "is_visible": False, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    
    # 联系信息
    {"field_key": "phone", "field_name": "电话", "field_type": "string", "field_width": 180, "field_order": 5, "is_visible": True, "is_required": False, "is_searchable": True, "is_sortable": True, "is_system": True},
    {"field_key": "email", "field_name": "邮箱", "field_type": "string", "field_width": 220, "field_order": 6, "is_visible": True, "is_required": False, "is_searchable": True, "is_sortable": True, "is_system": True},
    {"field_key": "contact_person", "field_name": "联系人", "field_type": "string", "field_width": 150, "field_order": 7, "is_visible": True, "is_required": False, "is_searchable": True, "is_sortable": True, "is_system": True},
    {"field_key": "contact_wechat", "field_name": "微信号", "field_type": "string", "field_width": 150, "field_order": 8, "is_visible": False, "is_required": False, "is_searchable": True, "is_sortable": True, "is_system": True},
    {"field_key": "contact_qq", "field_name": "QQ号", "field_type": "string", "field_width": 150, "field_order": 9, "is_visible": False, "is_required": False, "is_searchable": True, "is_sortable": True, "is_system": True},
    
    # 地址信息
    {"field_key": "province", "field_name": "省份", "field_type": "string", "field_width": 120, "field_order": 10, "is_visible": True, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    {"field_key": "city", "field_name": "城市", "field_type": "string", "field_width": 120, "field_order": 11, "is_visible": True, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    {"field_key": "district", "field_name": "区县", "field_type": "string", "field_width": 120, "field_order": 12, "is_visible": False, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    {"field_key": "address", "field_name": "注册地址", "field_type": "text", "field_width": 280, "field_order": 13, "is_visible": False, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    
    # 企业信息
    {"field_key": "industry", "field_name": "所属行业", "field_type": "string", "field_width": 150, "field_order": 14, "is_visible": True, "is_required": False, "is_searchable": True, "is_sortable": True, "is_system": True},
    {"field_key": "company_type", "field_name": "企业类型", "field_type": "string", "field_width": 150, "field_order": 15, "is_visible": False, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    {"field_key": "registered_capital", "field_name": "注册资本", "field_type": "string", "field_width": 150, "field_order": 16, "is_visible": False, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    {"field_key": "establish_date", "field_name": "成立日期", "field_type": "date", "field_width": 150, "field_order": 17, "is_visible": False, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    {"field_key": "employee_count", "field_name": "员工人数", "field_type": "number", "field_width": 120, "field_order": 18, "is_visible": False, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    {"field_key": "annual_revenue", "field_name": "年营收(万元)", "field_type": "number", "field_width": 150, "field_order": 19, "is_visible": False, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    
    # 客户管理
    {"field_key": "contact_status", "field_name": "联系状态", "field_type": "string", "field_width": 150, "field_order": 20, "is_visible": True, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    {"field_key": "level", "field_name": "客户等级", "field_type": "string", "field_width": 120, "field_order": 21, "is_visible": True, "is_required": False, "is_searchable": True, "is_sortable": True, "is_system": True},
    {"field_key": "source", "field_name": "来源渠道", "field_type": "string", "field_width": 150, "field_order": 22, "is_visible": True, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    {"field_key": "status", "field_name": "客户状态", "field_type": "number", "field_width": 120, "field_order": 23, "is_visible": True, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    {"field_key": "tags", "field_name": "标签", "field_type": "string", "field_width": 200, "field_order": 24, "is_visible": False, "is_required": False, "is_searchable": True, "is_sortable": True, "is_system": True},
    
    # 业务信息
    {"field_key": "store_name", "field_name": "门店名称", "field_type": "string", "field_width": 200, "field_order": 25, "is_visible": False, "is_required": False, "is_searchable": True, "is_sortable": True, "is_system": True},
    {"field_key": "is_chain", "field_name": "是否连锁", "field_type": "number", "field_width": 120, "field_order": 26, "is_visible": False, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    {"field_key": "business_scope", "field_name": "经营范围", "field_type": "text", "field_width": 280, "field_order": 27, "is_visible": False, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    {"field_key": "website", "field_name": "网址", "field_type": "string", "field_width": 200, "field_order": 28, "is_visible": False, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    
    # 跟进信息
    {"field_key": "last_follow_time", "field_name": "最后跟进时间", "field_type": "date", "field_width": 180, "field_order": 29, "is_visible": True, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    {"field_key": "last_deal_time", "field_name": "最后成交时间", "field_type": "date", "field_width": 180, "field_order": 30, "is_visible": False, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    
    # 评分与决策
    {"field_key": "customer_score", "field_name": "客户评分", "field_type": "number", "field_width": 120, "field_order": 31, "is_visible": False, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    {"field_key": "is_decision_maker", "field_name": "是否决策者", "field_type": "boolean", "field_width": 120, "field_order": 32, "is_visible": False, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    {"field_key": "decision_role", "field_name": "决策角色", "field_type": "string", "field_width": 150, "field_order": 33, "is_visible": False, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    {"field_key": "budget_range", "field_name": "预算范围", "field_type": "string", "field_width": 150, "field_order": 34, "is_visible": False, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    
    # 系统字段
    {"field_key": "owner_id", "field_name": "所属销售ID", "field_type": "number", "field_width": 120, "field_order": 35, "is_visible": False, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    {"field_key": "create_by", "field_name": "创建人ID", "field_type": "number", "field_width": 120, "field_order": 36, "is_visible": False, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    {"field_key": "create_time", "field_name": "创建时间", "field_type": "date", "field_width": 180, "field_order": 37, "is_visible": True, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
    {"field_key": "update_time", "field_name": "更新时间", "field_type": "date", "field_width": 180, "field_order": 38, "is_visible": False, "is_required": False, "is_searchable": False, "is_sortable": True, "is_system": True},
]

# 公海客户默认字段配置
DEFAULT_SEA_CUSTOMER_FIELDS = [
    {"field_key": "company_name", "field_name": "企业名称", "field_type": "string", "field_width": 250, "field_order": 1, "is_visible": True, "is_system": True},
    {"field_key": "contact_person", "field_name": "联系人", "field_type": "string", "field_width": 150, "field_order": 2, "is_visible": True, "is_system": True},
    {"field_key": "phone", "field_name": "电话", "field_type": "string", "field_width": 180, "field_order": 3, "is_visible": True, "is_system": True},
    {"field_key": "email", "field_name": "邮箱", "field_type": "string", "field_width": 220, "field_order": 4, "is_visible": True, "is_system": True},
    {"field_key": "industry", "field_name": "所属行业", "field_type": "string", "field_width": 150, "field_order": 5, "is_visible": True, "is_system": True},
    {"field_key": "province", "field_name": "省份", "field_type": "string", "field_width": 120, "field_order": 6, "is_visible": True, "is_system": True},
    {"field_key": "city", "field_name": "城市", "field_type": "string", "field_width": 120, "field_order": 7, "is_visible": True, "is_system": True},
    {"field_key": "level", "field_name": "客户等级", "field_type": "string", "field_width": 120, "field_order": 8, "is_visible": True, "is_system": True},
    {"field_key": "source", "field_name": "来源渠道", "field_type": "string", "field_width": 150, "field_order": 9, "is_visible": True, "is_system": True},
    {"field_key": "enter_reason", "field_name": "进入公海原因", "field_type": "string", "field_width": 200, "field_order": 10, "is_visible": True, "is_system": True},
    {"field_key": "claim_count", "field_name": "被领取次数", "field_type": "number", "field_width": 120, "field_order": 11, "is_visible": False, "is_system": True},
    {"field_key": "legal_person", "field_name": "法定代表人", "field_type": "string", "field_width": 150, "field_order": 12, "is_visible": False, "is_system": True},
    {"field_key": "credit_code", "field_name": "统一社会信用代码", "field_type": "string", "field_width": 220, "field_order": 13, "is_visible": False, "is_system": True},
    {"field_key": "business_status", "field_name": "经营状态", "field_type": "string", "field_width": 120, "field_order": 14, "is_visible": False, "is_system": True},
    {"field_key": "registered_capital", "field_name": "注册资本", "field_type": "string", "field_width": 150, "field_order": 15, "is_visible": False, "is_system": True},
    {"field_key": "establish_date", "field_name": "成立日期", "field_type": "date", "field_width": 150, "field_order": 16, "is_visible": False, "is_system": True},
    {"field_key": "company_type", "field_name": "企业类型", "field_type": "string", "field_width": 150, "field_order": 17, "is_visible": False, "is_system": True},
    {"field_key": "tags", "field_name": "标签", "field_type": "string", "field_width": 200, "field_order": 18, "is_visible": False, "is_system": True},
    {"field_key": "business_scope", "field_name": "经营范围", "field_type": "text", "field_width": 280, "field_order": 19, "is_visible": False, "is_system": True},
    {"field_key": "website", "field_name": "网址", "field_type": "string", "field_width": 200, "field_order": 20, "is_visible": False, "is_system": True},
    {"field_key": "address", "field_name": "注册地址", "field_type": "text", "field_width": 280, "field_order": 21, "is_visible": False, "is_system": True},
    {"field_key": "create_time", "field_name": "创建时间", "field_type": "date", "field_width": 180, "field_order": 22, "is_visible": True, "is_system": True},
]

# 线索管理默认字段配置
DEFAULT_LEAD_FIELDS = [
    {"field_key": "company_name", "field_name": "企业名称", "field_type": "string", "field_width": 250, "field_order": 1, "is_visible": True, "is_system": True},
    {"field_key": "contact_person", "field_name": "联系人", "field_type": "string", "field_width": 150, "field_order": 2, "is_visible": True, "is_system": True},
    {"field_key": "phone", "field_name": "联系电话", "field_type": "string", "field_width": 180, "field_order": 3, "is_visible": True, "is_system": True},
    {"field_key": "email", "field_name": "邮箱", "field_type": "string", "field_width": 220, "field_order": 4, "is_visible": True, "is_system": True},
    {"field_key": "position", "field_name": "职位", "field_type": "string", "field_width": 150, "field_order": 5, "is_visible": True, "is_system": True},
    {"field_key": "source", "field_name": "来源渠道", "field_type": "string", "field_width": 150, "field_order": 6, "is_visible": True, "is_system": True},
    {"field_key": "industry", "field_name": "行业", "field_type": "string", "field_width": 150, "field_order": 7, "is_visible": True, "is_system": True},
    {"field_key": "level", "field_name": "线索等级", "field_type": "string", "field_width": 120, "field_order": 8, "is_visible": True, "is_system": True},
    {"field_key": "status", "field_name": "状态", "field_type": "number", "field_width": 120, "field_order": 9, "is_visible": True, "is_system": True},
    {"field_key": "province", "field_name": "省份", "field_type": "string", "field_width": 120, "field_order": 10, "is_visible": False, "is_system": True},
    {"field_key": "city", "field_name": "城市", "field_type": "string", "field_width": 120, "field_order": 11, "is_visible": False, "is_system": True},
    {"field_key": "address", "field_name": "地址", "field_type": "text", "field_width": 280, "field_order": 12, "is_visible": False, "is_system": True},
    {"field_key": "remark", "field_name": "备注", "field_type": "text", "field_width": 280, "field_order": 13, "is_visible": False, "is_system": True},
    {"field_key": "convert_time", "field_name": "转化时间", "field_type": "date", "field_width": 180, "field_order": 14, "is_visible": False, "is_system": True},
    {"field_key": "customer_id", "field_name": "转化客户ID", "field_type": "number", "field_width": 120, "field_order": 15, "is_visible": False, "is_system": True},
    {"field_key": "owner_id", "field_name": "负责人ID", "field_type": "number", "field_width": 120, "field_order": 16, "is_visible": False, "is_system": True},
    {"field_key": "create_time", "field_name": "创建时间", "field_type": "date", "field_width": 180, "field_order": 17, "is_visible": True, "is_system": True},
]

# 商机管理默认字段配置
DEFAULT_OPPORTUNITY_FIELDS = [
    {"field_key": "name", "field_name": "商机名称", "field_type": "string", "field_width": 250, "field_order": 1, "is_visible": True, "is_system": True},
    {"field_key": "customer_id", "field_name": "客户ID", "field_type": "number", "field_width": 120, "field_order": 2, "is_visible": True, "is_system": True},
    {"field_key": "amount", "field_name": "预计金额", "field_type": "number", "field_width": 150, "field_order": 3, "is_visible": True, "is_system": True},
    {"field_key": "stage", "field_name": "阶段", "field_type": "string", "field_width": 150, "field_order": 4, "is_visible": True, "is_system": True},
    {"field_key": "probability", "field_name": "成功率", "field_type": "number", "field_width": 120, "field_order": 5, "is_visible": True, "is_system": True},
    {"field_key": "expected_close_date", "field_name": "预计成交日期", "field_type": "date", "field_width": 150, "field_order": 6, "is_visible": True, "is_system": True},
    {"field_key": "owner_id", "field_name": "负责人ID", "field_type": "number", "field_width": 120, "field_order": 7, "is_visible": True, "is_system": True},
    {"field_key": "status", "field_name": "状态", "field_type": "number", "field_width": 120, "field_order": 8, "is_visible": True, "is_system": True},
    {"field_key": "product_info", "field_name": "产品信息", "field_type": "text", "field_width": 280, "field_order": 9, "is_visible": False, "is_system": True},
    {"field_key": "remark", "field_name": "备注", "field_type": "text", "field_width": 280, "field_order": 10, "is_visible": False, "is_system": True},
    {"field_key": "close_date", "field_name": "实际成交日期", "field_type": "date", "field_width": 150, "field_order": 11, "is_visible": False, "is_system": True},
    {"field_key": "close_reason", "field_name": "关闭原因", "field_type": "string", "field_width": 150, "field_order": 12, "is_visible": False, "is_system": True},
    {"field_key": "quotation_id", "field_name": "关联报价ID", "field_type": "number", "field_width": 120, "field_order": 13, "is_visible": False, "is_system": True},
    {"field_key": "create_time", "field_name": "创建时间", "field_type": "date", "field_width": 180, "field_order": 14, "is_visible": True, "is_system": True},
]

# 报价管理默认字段配置
DEFAULT_QUOTATION_FIELDS = [
    {"field_key": "quotation_no", "field_name": "报价单号", "field_type": "string", "field_width": 180, "field_order": 1, "is_visible": True, "is_system": True},
    {"field_key": "quotation_title", "field_name": "报价标题", "field_type": "string", "field_width": 250, "field_order": 2, "is_visible": True, "is_system": True},
    {"field_key": "customer_id", "field_name": "客户ID", "field_type": "number", "field_width": 120, "field_order": 3, "is_visible": True, "is_system": True},
    {"field_key": "contact_person", "field_name": "联系人", "field_type": "string", "field_width": 150, "field_order": 4, "is_visible": True, "is_system": True},
    {"field_key": "total_amount", "field_name": "总金额", "field_type": "number", "field_width": 150, "field_order": 5, "is_visible": True, "is_system": True},
    {"field_key": "final_amount", "field_name": "最终金额", "field_type": "number", "field_width": 150, "field_order": 6, "is_visible": True, "is_system": True},
    {"field_key": "status", "field_name": "状态", "field_type": "number", "field_width": 120, "field_order": 7, "is_visible": True, "is_system": True},
    {"field_key": "valid_until", "field_name": "有效期至", "field_type": "date", "field_width": 150, "field_order": 8, "is_visible": True, "is_system": True},
    {"field_key": "discount", "field_name": "折扣", "field_type": "number", "field_width": 120, "field_order": 9, "is_visible": False, "is_system": True},
    {"field_key": "discount_amount", "field_name": "优惠金额", "field_type": "number", "field_width": 150, "field_order": 10, "is_visible": False, "is_system": True},
    {"field_key": "validity_days", "field_name": "有效天数", "field_type": "number", "field_width": 120, "field_order": 11, "is_visible": False, "is_system": True},
    {"field_key": "opportunity_id", "field_name": "商机ID", "field_type": "number", "field_width": 120, "field_order": 12, "is_visible": False, "is_system": True},
    {"field_key": "contract_id", "field_name": "关联合同ID", "field_type": "number", "field_width": 120, "field_order": 13, "is_visible": False, "is_system": True},
    {"field_key": "remark", "field_name": "备注", "field_type": "text", "field_width": 280, "field_order": 14, "is_visible": False, "is_system": True},
    {"field_key": "owner_id", "field_name": "创建人ID", "field_type": "number", "field_width": 120, "field_order": 15, "is_visible": False, "is_system": True},
    {"field_key": "create_time", "field_name": "创建时间", "field_type": "date", "field_width": 180, "field_order": 16, "is_visible": True, "is_system": True},
]

# 合同管理默认字段配置
DEFAULT_CONTRACT_FIELDS = [
    {"field_key": "contract_no", "field_name": "合同编号", "field_type": "string", "field_width": 180, "field_order": 1, "is_visible": True, "is_system": True},
    {"field_key": "contract_name", "field_name": "合同名称", "field_type": "string", "field_width": 250, "field_order": 2, "is_visible": True, "is_system": True},
    {"field_key": "customer_id", "field_name": "客户ID", "field_type": "number", "field_width": 120, "field_order": 3, "is_visible": True, "is_system": True},
    {"field_key": "contract_type", "field_name": "合同类型", "field_type": "string", "field_width": 150, "field_order": 4, "is_visible": True, "is_system": True},
    {"field_key": "total_amount", "field_name": "合同金额", "field_type": "number", "field_width": 150, "field_order": 5, "is_visible": True, "is_system": True},
    {"field_key": "paid_amount", "field_name": "已付金额", "field_type": "number", "field_width": 150, "field_order": 6, "is_visible": True, "is_system": True},
    {"field_key": "status", "field_name": "状态", "field_type": "number", "field_width": 120, "field_order": 7, "is_visible": True, "is_system": True},
    {"field_key": "start_date", "field_name": "开始日期", "field_type": "date", "field_width": 150, "field_order": 8, "is_visible": True, "is_system": True},
    {"field_key": "end_date", "field_name": "结束日期", "field_type": "date", "field_width": 150, "field_order": 9, "is_visible": True, "is_system": True},
    {"field_key": "sign_date", "field_name": "签订日期", "field_type": "date", "field_width": 150, "field_order": 10, "is_visible": False, "is_system": True},
    {"field_key": "payment_method", "field_name": "付款方式", "field_type": "string", "field_width": 150, "field_order": 11, "is_visible": False, "is_system": True},
    {"field_key": "contact_person", "field_name": "联系人", "field_type": "string", "field_width": 150, "field_order": 12, "is_visible": False, "is_system": True},
    {"field_key": "opportunity_id", "field_name": "商机ID", "field_type": "number", "field_width": 120, "field_order": 13, "is_visible": False, "is_system": True},
    {"field_key": "quotation_id", "field_name": "报价ID", "field_type": "number", "field_width": 120, "field_order": 14, "is_visible": False, "is_system": True},
    {"field_key": "remark", "field_name": "备注", "field_type": "text", "field_width": 280, "field_order": 15, "is_visible": False, "is_system": True},
    {"field_key": "owner_id", "field_name": "负责人ID", "field_type": "number", "field_width": 120, "field_order": 16, "is_visible": False, "is_system": True},
    {"field_key": "create_time", "field_name": "创建时间", "field_type": "date", "field_width": 180, "field_order": 17, "is_visible": True, "is_system": True},
]

# 交付管理默认字段配置
DEFAULT_DELIVERY_FIELDS = [
    {"field_key": "delivery_no", "field_name": "交付单号", "field_type": "string", "field_width": 180, "field_order": 1, "is_visible": True, "is_system": True},
    {"field_key": "contract_id", "field_name": "合同ID", "field_type": "number", "field_width": 120, "field_order": 2, "is_visible": True, "is_system": True},
    {"field_key": "customer_id", "field_name": "客户ID", "field_type": "number", "field_width": 120, "field_order": 3, "is_visible": True, "is_system": True},
    {"field_key": "delivery_type", "field_name": "交付类型", "field_type": "string", "field_width": 150, "field_order": 4, "is_visible": True, "is_system": True},
    {"field_key": "delivery_date", "field_name": "交付日期", "field_type": "date", "field_width": 150, "field_order": 5, "is_visible": True, "is_system": True},
    {"field_key": "status", "field_name": "状态", "field_type": "number", "field_width": 120, "field_order": 6, "is_visible": True, "is_system": True},
    {"field_key": "accept_date", "field_name": "验收日期", "field_type": "date", "field_width": 150, "field_order": 7, "is_visible": True, "is_system": True},
    {"field_key": "accept_status", "field_name": "验收状态", "field_type": "number", "field_width": 120, "field_order": 8, "is_visible": True, "is_system": True},
    {"field_key": "remark", "field_name": "备注", "field_type": "text", "field_width": 280, "field_order": 9, "is_visible": False, "is_system": True},
    {"field_key": "owner_id", "field_name": "负责人ID", "field_type": "number", "field_width": 120, "field_order": 10, "is_visible": False, "is_system": True},
    {"field_key": "create_time", "field_name": "创建时间", "field_type": "date", "field_width": 180, "field_order": 11, "is_visible": True, "is_system": True},
]

# 客户回访默认字段配置
DEFAULT_FOLLOW_UP_FIELDS = [
    {"field_key": "customer_id", "field_name": "客户ID", "field_type": "number", "field_width": 120, "field_order": 1, "is_visible": True, "is_system": True},
    {"field_key": "contract_id", "field_name": "合同ID", "field_type": "number", "field_width": 120, "field_order": 2, "is_visible": True, "is_system": True},
    {"field_key": "follow_type", "field_name": "回访类型", "field_type": "string", "field_width": 150, "field_order": 3, "is_visible": True, "is_system": True},
    {"field_key": "follow_time", "field_name": "回访时间", "field_type": "date", "field_width": 180, "field_order": 4, "is_visible": True, "is_system": True},
    {"field_key": "follow_person", "field_name": "回访人", "field_type": "number", "field_width": 120, "field_order": 5, "is_visible": True, "is_system": True},
    {"field_key": "content", "field_name": "回访内容", "field_type": "text", "field_width": 280, "field_order": 6, "is_visible": True, "is_system": True},
    {"field_key": "feedback", "field_name": "客户反馈", "field_type": "text", "field_width": 280, "field_order": 7, "is_visible": True, "is_system": True},
    {"field_key": "satisfaction", "field_name": "满意度", "field_type": "number", "field_width": 120, "field_order": 8, "is_visible": True, "is_system": True},
    {"field_key": "status", "field_name": "状态", "field_type": "number", "field_width": 120, "field_order": 9, "is_visible": True, "is_system": True},
    {"field_key": "next_follow_time", "field_name": "下次回访时间", "field_type": "date", "field_width": 180, "field_order": 10, "is_visible": False, "is_system": True},
    {"field_key": "problem", "field_name": "问题记录", "field_type": "text", "field_width": 280, "field_order": 11, "is_visible": False, "is_system": True},
    {"field_key": "resolution", "field_name": "解决方案", "field_type": "text", "field_width": 280, "field_order": 12, "is_visible": False, "is_system": True},
    {"field_key": "create_time", "field_name": "创建时间", "field_type": "date", "field_width": 180, "field_order": 13, "is_visible": True, "is_system": True},
]

# 续费管理默认字段配置
DEFAULT_RENEWAL_FIELDS = [
    {"field_key": "contract_id", "field_name": "原合同ID", "field_type": "number", "field_width": 120, "field_order": 1, "is_visible": True, "is_system": True},
    {"field_key": "customer_id", "field_name": "客户ID", "field_type": "number", "field_width": 120, "field_order": 2, "is_visible": True, "is_system": True},
    {"field_key": "renewal_contract_no", "field_name": "续费合同编号", "field_type": "string", "field_width": 180, "field_order": 3, "is_visible": True, "is_system": True},
    {"field_key": "renewal_amount", "field_name": "续费金额", "field_type": "number", "field_width": 150, "field_order": 4, "is_visible": True, "is_system": True},
    {"field_key": "renewal_start_date", "field_name": "续费开始日期", "field_type": "date", "field_width": 150, "field_order": 5, "is_visible": True, "is_system": True},
    {"field_key": "renewal_end_date", "field_name": "续费结束日期", "field_type": "date", "field_width": 150, "field_order": 6, "is_visible": True, "is_system": True},
    {"field_key": "status", "field_name": "状态", "field_type": "number", "field_width": 120, "field_order": 7, "is_visible": True, "is_system": True},
    {"field_key": "reminder_date", "field_name": "提醒日期", "field_type": "date", "field_width": 150, "field_order": 8, "is_visible": True, "is_system": True},
    {"field_key": "reminder_status", "field_name": "提醒状态", "field_type": "number", "field_width": 120, "field_order": 9, "is_visible": False, "is_system": True},
    {"field_key": "owner_id", "field_name": "负责人ID", "field_type": "number", "field_width": 120, "field_order": 10, "is_visible": False, "is_system": True},
    {"field_key": "remark", "field_name": "备注", "field_type": "text", "field_width": 280, "field_order": 11, "is_visible": False, "is_system": True},
    {"field_key": "create_time", "field_name": "创建时间", "field_type": "date", "field_width": 180, "field_order": 12, "is_visible": True, "is_system": True},
]

# 工单管理默认字段配置
DEFAULT_TICKET_FIELDS = [
    {"field_key": "title", "field_name": "工单标题", "field_type": "string", "field_width": 250, "field_order": 1, "is_visible": True, "is_system": True},
    {"field_key": "ticket_type", "field_name": "工单类型", "field_type": "string", "field_width": 150, "field_order": 2, "is_visible": True, "is_system": True},
    {"field_key": "priority", "field_name": "优先级", "field_type": "string", "field_width": 120, "field_order": 3, "is_visible": True, "is_system": True},
    {"field_key": "status", "field_name": "状态", "field_type": "string", "field_width": 120, "field_order": 4, "is_visible": True, "is_system": True},
    {"field_key": "customer_id", "field_name": "客户ID", "field_type": "number", "field_width": 120, "field_order": 5, "is_visible": True, "is_system": True},
    {"field_key": "customer_name", "field_name": "客户名称", "field_type": "string", "field_width": 200, "field_order": 6, "is_visible": True, "is_system": True},
    {"field_key": "contact_name", "field_name": "联系人", "field_type": "string", "field_width": 150, "field_order": 7, "is_visible": True, "is_system": True},
    {"field_key": "contact_phone", "field_name": "联系电话", "field_type": "string", "field_width": 180, "field_order": 8, "is_visible": True, "is_system": True},
    {"field_key": "contact_email", "field_name": "联系邮箱", "field_type": "string", "field_width": 220, "field_order": 9, "is_visible": False, "is_system": True},
    {"field_key": "assignee_id", "field_name": "处理人ID", "field_type": "number", "field_width": 120, "field_order": 10, "is_visible": True, "is_system": True},
    {"field_key": "department", "field_name": "所属部门", "field_type": "string", "field_width": 150, "field_order": 11, "is_visible": False, "is_system": True},
    {"field_key": "source", "field_name": "来源", "field_type": "string", "field_width": 120, "field_order": 12, "is_visible": False, "is_system": True},
    {"field_key": "satisfaction", "field_name": "满意度", "field_type": "number", "field_width": 120, "field_order": 13, "is_visible": False, "is_system": True},
    {"field_key": "resolution", "field_name": "解决方案", "field_type": "text", "field_width": 280, "field_order": 14, "is_visible": False, "is_system": True},
    {"field_key": "closed_at", "field_name": "关闭时间", "field_type": "date", "field_width": 180, "field_order": 15, "is_visible": False, "is_system": True},
    {"field_key": "create_time", "field_name": "创建时间", "field_type": "date", "field_width": 180, "field_order": 16, "is_visible": True, "is_system": True},
]

# 模块默认字段映射
MODULE_DEFAULT_FIELDS = {
    "customer": DEFAULT_CUSTOMER_FIELDS,
    "sea_customer": DEFAULT_SEA_CUSTOMER_FIELDS,
    "lead": DEFAULT_LEAD_FIELDS,
    "opportunity": DEFAULT_OPPORTUNITY_FIELDS,
    "quotation": DEFAULT_QUOTATION_FIELDS,
    "contract": DEFAULT_CONTRACT_FIELDS,
    "delivery": DEFAULT_DELIVERY_FIELDS,
    "follow_up": DEFAULT_FOLLOW_UP_FIELDS,
    "renewal": DEFAULT_RENEWAL_FIELDS,
    "ticket": DEFAULT_TICKET_FIELDS,
}
