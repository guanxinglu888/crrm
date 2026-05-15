"""
创建 field_config 表并初始化所有模块的默认字段配置
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from sqlalchemy import create_engine, text
from app.core.config import settings
from app.models.customer_field_config import MODULE_DEFAULT_FIELDS


def create_table():
    """创建 field_config 表"""
    engine = create_engine(settings.DATABASE_URL)
    
    with engine.connect() as conn:
        # 检查表是否已存在
        result = conn.execute(text("""
            SELECT COUNT(*) as count FROM information_schema.tables 
            WHERE table_schema = DATABASE() AND table_name = 'field_config'
        """))
        exists = result.fetchone()[0] > 0
        
        if exists:
            return True
        
        # 创建表
        conn.execute(text("""
            CREATE TABLE field_config (
                id BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
                module_type VARCHAR(50) NOT NULL DEFAULT 'customer' COMMENT '模块类型',
                field_key VARCHAR(50) NOT NULL COMMENT '字段标识(英文)',
                field_name VARCHAR(100) NOT NULL COMMENT '字段显示名称(中文)',
                field_type VARCHAR(20) DEFAULT 'string' COMMENT '字段类型',
                field_width INT DEFAULT 120 COMMENT '列表列宽(px)',
                field_order INT DEFAULT 0 COMMENT '显示顺序',
                is_visible TINYINT(1) DEFAULT 1 COMMENT '是否显示',
                is_required TINYINT(1) DEFAULT 0 COMMENT '是否必填',
                is_searchable TINYINT(1) DEFAULT 0 COMMENT '是否可搜索',
                is_sortable TINYINT(1) DEFAULT 1 COMMENT '是否可排序',
                default_value VARCHAR(200) DEFAULT NULL COMMENT '默认值',
                placeholder VARCHAR(100) DEFAULT NULL COMMENT '输入占位符',
                options TEXT DEFAULT NULL COMMENT '下拉选项(JSON数组)',
                validation_rule VARCHAR(200) DEFAULT NULL COMMENT '验证规则',
                help_text VARCHAR(200) DEFAULT NULL COMMENT '字段说明',
                width_class VARCHAR(20) DEFAULT 'medium' COMMENT '表单宽度',
                is_system TINYINT(1) DEFAULT 0 COMMENT '是否系统字段',
                create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
                update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
                UNIQUE KEY uk_module_field (module_type, field_key)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='通用字段配置表'
        """))
        
        conn.commit()
        return True


def init_all_modules():
    """初始化所有模块的默认字段配置"""
    engine = create_engine(settings.DATABASE_URL)
    
    with engine.connect() as conn:
        for module_type, fields in MODULE_DEFAULT_FIELDS.items():
            # 检查该模块是否已有数据
            result = conn.execute(text(
                "SELECT COUNT(*) as count FROM field_config WHERE module_type = :module_type"
            ), {"module_type": module_type})
            count = result.fetchone()[0]
            
            if count > 0:
                continue
            
            # 插入默认字段配置
            for field in fields:
                field_data = field.copy()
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
                """), {
                    "module_type": module_type,
                    "field_key": field_data['field_key'],
                    "field_name": field_data['field_name'],
                    "field_type": field_data['field_type'],
                    "field_width": field_data.get('field_width', 120),
                    "field_order": field_data.get('field_order', 0),
                    "is_visible": field_data.get('is_visible', True),
                    "is_required": field_data.get('is_required', False),
                    "is_searchable": field_data.get('is_searchable', False),
                    "is_sortable": field_data.get('is_sortable', True),
                    "is_system": field_data.get('is_system', True)
                })
            
            conn.commit()
        
        pass


if __name__ == "__main__":
    if create_table():
        init_all_modules()
