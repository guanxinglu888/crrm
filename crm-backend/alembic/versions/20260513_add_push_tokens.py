"""add push_tokens table for mobile app

Revision ID: 005_push_tokens
Revises: 20260511_customer_enhancement
Create Date: 2026-05-13
"""
from alembic import op
import sqlalchemy as sa
from datetime import datetime


def upgrade():
    # 创建 push_tokens 表
    op.create_table(
        'push_tokens',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('platform', sa.String(16), nullable=False),
        sa.Column('token', sa.String(512), nullable=False),
        sa.Column('device_id', sa.String(128), nullable=True, server_default=''),
        sa.Column('device_model', sa.String(64), nullable=True, server_default=''),
        sa.Column('os_version', sa.String(32), nullable=True, server_default=''),
        sa.Column('app_version', sa.String(16), nullable=True, server_default=''),
        sa.Column('is_active', sa.Boolean(), nullable=True, server_default='1'),
        sa.Column('last_active_time', sa.DateTime(), server_default=sa.func.now()),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id', 'device_id', name='uk_push_token_user_device')
    )
    
    # 添加索引以优化查询性能
    op.create_index('idx_push_tokens_user_id', 'push_tokens', ['user_id'])
    op.create_index('idx_push_tokens_device_id', 'push_tokens', ['device_id'])
    op.create_index('idx_push_tokens_is_active', 'push_tokens', ['is_active'])
    

def downgrade():
    # 删除索引
    op.drop_index('idx_push_tokens_is_active', table_name='push_tokens')
    op.drop_index('idx_push_tokens_device_id', table_name='push_tokens')
    op.drop_index('idx_push_tokens_user_id', table_name='push_tokens')
    
    # 删除表
    op.drop_table('push_tokens')
