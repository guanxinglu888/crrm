"""
添加报价单成交金额字段
运行方式: python -m app.scripts.add_deal_amount_field
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text, create_engine
from app.core.config import settings

def add_deal_amount_field():
    engine = create_engine(settings.DATABASE_URL)

    with engine.connect() as conn:
        # 查看当前表结构
        result = conn.execute(text("SHOW COLUMNS FROM quotation"))
        existing_columns = {row[0] for row in result}

        # 需要添加的字段
        columns_to_add = [
            ("deal_amount", "DECIMAL(15, 2) DEFAULT NULL COMMENT '成交金额'", None),
        ]

        added_count = 0
        for col_name, col_type, default_val in columns_to_add:
            if col_name not in existing_columns:
                try:
                    sql = f"ALTER TABLE quotation ADD COLUMN {col_name} {col_type}"
                    conn.execute(text(sql))
                    conn.commit()
                    added_count += 1
                except Exception as e:
                    pass
            else:
                pass

        

if __name__ == "__main__":
    add_deal_amount_field()
