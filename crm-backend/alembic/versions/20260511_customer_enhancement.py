"""添加customer表增强字段 - 用于线索转化时全量同步数据

Revision ID: 20260511_customer_enhancement
Revises: 20250509_enhanced_core_models_240_fields
Create Date: 2026-05-11
"""
from alembic import op
import sqlalchemy as sa

revision = '20260511_customer_enhancement'
down_revision = '20250509_enhanced_core_models_240_fields'
branch_labels = None
depends_on = None


def upgrade():
    # 添加customer表增强字段
    op.add_column('customer', sa.Column('budget_range', sa.String(100), comment='预算范围'))
    op.add_column('customer', sa.Column('customer_score', sa.Integer(), server_default='0', comment='客户评分 0-100'))
    op.add_column('customer', sa.Column('is_decision_maker', sa.Boolean(), server_default='0', comment='联系人是否为决策者'))
    op.add_column('customer', sa.Column('decision_role', sa.String(100), comment='决策角色'))
    op.add_column('customer', sa.Column('contact_wechat', sa.String(50), comment='微信号'))
    op.add_column('customer', sa.Column('contact_qq', sa.String(20), comment='QQ号'))
    op.add_column('customer', sa.Column('employee_count', sa.Integer(), comment='企业员工人数'))
    op.add_column('customer', sa.Column('annual_revenue', sa.DECIMAL(14, 2), comment='企业年营收（万元）'))
    op.add_column('customer', sa.Column('converted_from_lead_id', sa.BigInteger(), comment='转化来源线索ID'))


def downgrade():
    op.drop_column('customer', 'converted_from_lead_id')
    op.drop_column('customer', 'annual_revenue')
    op.drop_column('customer', 'employee_count')
    op.drop_column('customer', 'contact_qq')
    op.drop_column('customer', 'contact_wechat')
    op.drop_column('customer', 'decision_role')
    op.drop_column('customer', 'is_decision_maker')
    op.drop_column('customer', 'customer_score')
    op.drop_column('customer', 'budget_range')
