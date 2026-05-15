"""
初始化客户列表字段配置
根据 Customer 模型中的实际字段生成默认配置
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from sqlalchemy import create_engine, text
from app.core.config import settings

# 客户模型中的实际字段列表（与数据库表结构对应）
CUSTOMER_FIELDS = [
    # 基础信息
    {"field_key": "company_name", "field_name": "企业名称", "field_type": "string", "field_width": 200, "field_order": 1, "is_visible": True, "is_searchable": True},
    {"field_key": "legal_person", "field_name": "法定代表人", "field_type": "string", "field_width": 120, "field_order": 2, "is_visible": True, "is_searchable": True},
    {"field_key": "credit_code", "field_name": "统一社会信用代码", "field_type": "string", "field_width": 180, "field_order": 3, "is_visible": False, "is_searchable": True},
    {"field_key": "business_status", "field_name": "经营状态", "field_type": "string", "field_width": 100, "field_order": 4, "is_visible": False, "is_searchable": False},

    # 联系信息
    {"field_key": "phone", "field_name": "电话", "field_type": "string", "field_width": 130, "field_order": 5, "is_visible": True, "is_searchable": True},
    {"field_key": "email", "field_name": "邮箱", "field_type": "string", "field_width": 180, "field_order": 6, "is_visible": True, "is_searchable": True},
    {"field_key": "contact_person", "field_name": "联系人", "field_type": "string", "field_width": 100, "field_order": 7, "is_visible": True, "is_searchable": True},
    {"field_key": "contact_wechat", "field_name": "微信号", "field_type": "string", "field_width": 120, "field_order": 8, "is_visible": False, "is_searchable": True},
    {"field_key": "contact_qq", "field_name": "QQ号", "field_type": "string", "field_width": 100, "field_order": 9, "is_visible": False, "is_searchable": True},

    # 地址信息
    {"field_key": "province", "field_name": "省份", "field_type": "string", "field_width": 80, "field_order": 10, "is_visible": True, "is_searchable": False},
    {"field_key": "city", "field_name": "城市", "field_type": "string", "field_width": 80, "field_order": 11, "is_visible": True, "is_searchable": False},
    {"field_key": "district", "field_name": "区县", "field_type": "string", "field_width": 80, "field_order": 12, "is_visible": False, "is_searchable": False},
    {"field_key": "address", "field_name": "注册地址", "field_type": "text", "field_width": 200, "field_order": 13, "is_visible": False, "is_searchable": False},

    # 企业信息
    {"field_key": "industry", "field_name": "所属行业", "field_type": "string", "field_width": 120, "field_order": 14, "is_visible": True, "is_searchable": True},
    {"field_key": "company_type", "field_name": "企业类型", "field_type": "string", "field_width": 120, "field_order": 15, "is_visible": False, "is_searchable": False},
    {"field_key": "registered_capital", "field_name": "注册资本", "field_type": "string", "field_width": 120, "field_order": 16, "is_visible": False, "is_searchable": False},
    {"field_key": "establish_date", "field_name": "成立日期", "field_type": "date", "field_width": 120, "field_order": 17, "is_visible": False, "is_searchable": False},
    {"field_key": "employee_count", "field_name": "员工人数", "field_type": "number", "field_width": 90, "field_order": 18, "is_visible": False, "is_searchable": False},
    {"field_key": "annual_revenue", "field_name": "年营收(万元)", "field_type": "number", "field_width": 120, "field_order": 19, "is_visible": False, "is_searchable": False},

    # 客户管理
    {"field_key": "level", "field_name": "客户等级", "field_type": "string", "field_width": 90, "field_order": 20, "is_visible": True, "is_searchable": True},
    {"field_key": "source", "field_name": "来源渠道", "field_type": "string", "field_width": 100, "field_order": 21, "is_visible": True, "is_searchable": False},
    {"field_key": "status", "field_name": "客户状态", "field_type": "number", "field_width": 90, "field_order": 22, "is_visible": True, "is_searchable": False},
    {"field_key": "tags", "field_name": "标签", "field_type": "string", "field_width": 150, "field_order": 23, "is_visible": False, "is_searchable": True},

    # 业务信息
    {"field_key": "store_name", "field_name": "门店名称", "field_type": "string", "field_width": 150, "field_order": 24, "is_visible": False, "is_searchable": True},
    {"field_key": "is_chain", "field_name": "是否连锁", "field_type": "number", "field_width": 90, "field_order": 25, "is_visible": False, "is_searchable": False},
    {"field_key": "business_scope", "field_name": "经营范围", "field_type": "text", "field_width": 200, "field_order": 26, "is_visible": False, "is_searchable": False},
    {"field_key": "website", "field_name": "网址", "field_type": "string", "field_width": 150, "field_order": 27, "is_visible": False, "is_searchable": False},

    # 跟进信息
    {"field_key": "last_follow_time", "field_name": "最后跟进时间", "field_type": "date", "field_width": 160, "field_order": 28, "is_visible": True, "is_searchable": False},
    {"field_key": "last_deal_time", "field_name": "最后成交时间", "field_type": "date", "field_width": 160, "field_order": 29, "is_visible": False, "is_searchable": False},

    # 评分与决策
    {"field_key": "customer_score", "field_name": "客户评分", "field_type": "number", "field_width": 90, "field_order": 30, "is_visible": False, "is_searchable": False},
    {"field_key": "is_decision_maker", "field_name": "是否决策者", "field_type": "boolean", "field_width": 100, "field_order": 31, "is_visible": False, "is_searchable": False},
    {"field_key": "decision_role", "field_name": "决策角色", "field_type": "string", "field_width": 120, "field_order": 32, "is_visible": False, "is_searchable": False},
    {"field_key": "budget_range", "field_name": "预算范围", "field_type": "string", "field_width": 120, "field_order": 33, "is_visible": False, "is_searchable": False},

    # 系统字段
    {"field_key": "owner_id", "field_name": "所属销售ID", "field_type": "number", "field_width": 100, "field_order": 34, "is_visible": False, "is_searchable": False},
    {"field_key": "create_by", "field_name": "创建人ID", "field_type": "number", "field_width": 100, "field_order": 35, "is_visible": False, "is_searchable": False},
    {"field_key": "create_time", "field_name": "创建时间", "field_type": "date", "field_width": 160, "field_order": 36, "is_visible": True, "is_searchable": False},
    {"field_key": "update_time", "field_name": "更新时间", "field_type": "date", "field_width": 160, "field_order": 37, "is_visible": False, "is_searchable": False},
]


def init_customer_field_config():
    """初始化客户字段配置"""
    engine = create_engine(settings.DATABASE_URL)

    with engine.connect() as conn:
        # 检查是否已有数据
        result = conn.execute(text("SELECT COUNT(*) as count FROM customer_field_config"))
        count = result.fetchone()[0]

        if count > 0:
            return

        # 插入默认字段配置
        for field in CUSTOMER_FIELDS:
            conn.execute(text("""
                INSERT INTO customer_field_config (
                    field_key, field_name, field_type, field_width, field_order,
                    is_visible, is_required, is_searchable, is_sortable, is_system
                ) VALUES (
                    :field_key, :field_name, :field_type, :field_width, :field_order,
                    :is_visible, 0, :is_searchable, 1, 1
                )
            """), field)

        conn.commit()


if __name__ == "__main__":
    init_customer_field_config()
