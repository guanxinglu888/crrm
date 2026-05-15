"""
初始化所有模块字段配置
支持多模块：customer/sea_customer/lead/opportunity/quotation/contract/delivery/follow_up/renewal/ticket
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from sqlalchemy import create_engine, text
from app.core.config import settings
from app.models.customer_field_config import MODULE_DEFAULT_FIELDS


def init_module_field_config(module_type: str, fields: list):
    """初始化指定模块的字段配置"""
    engine = create_engine(settings.DATABASE_URL)

    with engine.connect() as conn:
        # 检查该模块是否已有数据
        result = conn.execute(text(
            "SELECT COUNT(*) as count FROM field_config WHERE module_type = :module_type"
        ), {"module_type": module_type})
        count = result.fetchone()[0]

        if count > 0:
            return

        # 插入默认字段配置
        for field in fields:
            field_data = field.copy()
            field_data['module_type'] = module_type
            field_data.setdefault('is_required', False)
            field_data.setdefault('is_searchable', False)
            field_data.setdefault('is_sortable', True)
            field_data.setdefault('is_system', True)

            conn.execute(text("""
                INSERT INTO field_config (
                    module_type, field_key, field_name, field_type, field_width, field_order,
                    is_visible, is_required, is_searchable, is_sortable, is_system
                ) VALUES (
                    :module_type, :field_key, :field_name, :field_type, :field_width, :field_order,
                    :is_visible, :is_required, :is_searchable, :is_sortable, :is_system
                )
            """), field_data)

        conn.commit()


def init_all_field_configs():
    """初始化所有模块字段配置"""
    for module_type, fields in MODULE_DEFAULT_FIELDS.items():
        try:
            init_module_field_config(module_type, fields)
        except Exception as e:
            pass


if __name__ == "__main__":
    init_all_field_configs()
