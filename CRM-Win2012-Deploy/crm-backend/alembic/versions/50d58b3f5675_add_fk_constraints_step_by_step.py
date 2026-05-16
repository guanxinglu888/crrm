"""add_fk_constraints_step_by_step

Revision ID: 50d58b3f5675
Revises: 27ea6fd59d1d
Create Date: 2026-05-08 06:22:47.202091

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

revision: str = '50d58b3f5675'
down_revision: Union[str, Sequence[str], None] = '27ea6fd59d1d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    conn = op.get_bind()

    # Step 1: Ensure all FK columns are BIGINT UNSIGNED to match user.id
    fk_columns = {
        'customer': ['owner_id', 'create_by'],
        'lead': ['owner_id', 'customer_id'],
        'opportunity': ['customer_id', 'owner_id', 'quotation_id'],
        'quotation': ['customer_id', 'owner_id', 'opportunity_id', 'contract_id'],
        'contract': ['customer_id', 'owner_id', 'opportunity_id', 'quotation_id'],
        'contract_payment': ['contract_id', 'customer_id', 'owner_id'],
        'delivery': ['contract_id', 'customer_id', 'owner_id'],
        'delivery_item': ['delivery_id', 'product_id'],
        'quotation_item': ['quotation_id', 'product_id'],
        'follow_up': ['customer_id', 'contract_id', 'follow_person'],
        'renewal': ['contract_id', 'customer_id', 'owner_id'],
        'reminder': ['owner_id'],
        'performance': ['owner_id'],
        'cost_profit': ['owner_id', 'contract_id'],
        'approval_request': ['requester_id'],
        'approval_node': ['request_id', 'approver_id'],
        'notification_log': ['user_id'],
        'operation_log': ['user_id'],
        'sea_customer': ['last_owner_id'],
    }

    # Get current column types
    for table, columns in fk_columns.items():
        for col in columns:
            result = conn.execute(sa.text(
                f"SELECT COLUMN_TYPE FROM INFORMATION_SCHEMA.COLUMNS "
                f"WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = :table AND COLUMN_NAME = :col"
            ), {"table": table, "col": col})
            row = result.fetchone()
            if row and 'bigint' not in row[0].lower():
                conn.execute(sa.text(
                    f"ALTER TABLE `{table}` MODIFY COLUMN `{col}` BIGINT UNSIGNED"
                ))

    # Also ensure all id columns are BIGINT UNSIGNED
    id_tables = ['user', 'customer', 'sea_customer', 'lead', 'opportunity', 'product',
                 'quotation', 'contract', 'delivery', 'approval_request']
    for table in id_tables:
        result = conn.execute(sa.text(
            f"SELECT COLUMN_TYPE FROM INFORMATION_SCHEMA.COLUMNS "
            f"WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = :table AND COLUMN_NAME = 'id'"
        ), {"table": table})
        row = result.fetchone()
        if row and 'bigint' not in row[0].lower():
            conn.execute(sa.text(f"ALTER TABLE `{table}` MODIFY COLUMN `id` BIGINT UNSIGNED AUTO_INCREMENT"))

    # Step 2: Add indexes
    indexes = [
        ('ix_approval_request_status', 'approval_request', ['status'], False),
        ('ix_approval_requester_status', 'approval_request', ['requester_id', 'status'], False),
        ('ix_contract_customer_status', 'contract', ['customer_id', 'status'], False),
        ('ix_contract_owner_id', 'contract', ['owner_id'], False),
        ('ix_contract_owner_type', 'contract', ['owner_id', 'contract_type'], False),
        ('ix_contract_status', 'contract', ['status'], False),
        ('ix_cost_profit_owner_id', 'cost_profit', ['owner_id'], False),
        ('ix_costprofit_owner_contract', 'cost_profit', ['owner_id', 'contract_id'], False),
        ('ix_customer_industry', 'customer', ['industry'], False),
        ('ix_customer_level', 'customer', ['level'], False),
        ('ix_customer_owner_id', 'customer', ['owner_id'], False),
        ('ix_customer_province', 'customer', ['province'], False),
        ('ix_customer_status', 'customer', ['status'], False),
        ('ix_delivery_contract_status', 'delivery', ['contract_id', 'status'], False),
        ('ix_delivery_owner_id', 'delivery', ['owner_id'], False),
        ('ix_delivery_status', 'delivery', ['status'], False),
        ('ix_delivery_item_delivery', 'delivery_item', ['delivery_id'], False),
        ('ix_follow_up_status', 'follow_up', ['status'], False),
        ('ix_followup_customer_status', 'follow_up', ['customer_id', 'status'], False),
        ('ix_lead_level', 'lead', ['level'], False),
        ('ix_lead_owner_id', 'lead', ['owner_id'], False),
        ('ix_lead_owner_status', 'lead', ['owner_id', 'status'], False),
        ('ix_lead_source', 'lead', ['source'], False),
        ('ix_lead_status', 'lead', ['status'], False),
        ('ix_notification_user_type', 'notification_log', ['user_id', 'type'], False),
        ('ix_operation_log_path_time', 'operation_log', ['path', 'create_time'], False),
        ('ix_operation_log_user', 'operation_log', ['user_id'], False),
        ('ix_opportunity_customer_status', 'opportunity', ['customer_id', 'status'], False),
        ('ix_opportunity_owner_id', 'opportunity', ['owner_id'], False),
        ('ix_opportunity_owner_stage', 'opportunity', ['owner_id', 'stage'], False),
        ('ix_opportunity_stage', 'opportunity', ['stage'], False),
        ('ix_opportunity_status', 'opportunity', ['status'], False),
        ('ix_performance_owner_year_month', 'performance', ['owner_id', 'year', 'month'], True),
        ('ix_quotation_customer_status', 'quotation', ['customer_id', 'status'], False),
        ('ix_quotation_owner_id', 'quotation', ['owner_id'], False),
        ('ix_quotation_status', 'quotation', ['status'], False),
        ('ix_quotation_item_quotation', 'quotation_item', ['quotation_id'], False),
        ('ix_reminder_owner_id', 'reminder', ['owner_id'], False),
        ('ix_reminder_owner_status', 'reminder', ['owner_id', 'status'], False),
        ('ix_reminder_status', 'reminder', ['status'], False),
        ('ix_reminder_type_time', 'reminder', ['reminder_type', 'reminder_time'], False),
        ('ix_renewal_contract_status', 'renewal', ['contract_id', 'status'], False),
        ('ix_renewal_owner_id', 'renewal', ['owner_id'], False),
        ('ix_renewal_status', 'renewal', ['status'], False),
        ('ix_sea_customer_credit_code', 'sea_customer', ['credit_code'], True),
        ('ix_sea_customer_industry', 'sea_customer', ['industry'], False),
    ]
    for idx_name, table, columns, unique in indexes:
        try:
            col_list = ', '.join([f'`{c}`' for c in columns])
            conn.execute(sa.text(
                f"CREATE {'UNIQUE ' if unique else ''}INDEX `{idx_name}` ON `{table}` ({col_list})"
            ))
        except Exception:
            pass

    # Step 3: Add new columns to sea_customer
    for col_name, col_type, col_comment in [
        ('contact_person', 'VARCHAR(100)', '联系人'),
        ('level', 'VARCHAR(10)', '客户等级 A/B/C/D'),
        ('source', 'VARCHAR(100)', '来源渠道'),
        ('tags', 'VARCHAR(500)', '标签'),
    ]:
        try:
            conn.execute(sa.text(
                f"ALTER TABLE `sea_customer` ADD COLUMN `{col_name}` {col_type} COMMENT '{col_comment}'"
            ))
        except Exception:
            pass

    # Step 4: Add foreign keys
    foreign_keys = [
        ('approval_node', 'request_id', 'approval_request', 'id'),
        ('approval_node', 'approver_id', 'user', 'id'),
        ('approval_request', 'requester_id', 'user', 'id'),
        ('contract', 'customer_id', 'customer', 'id'),
        ('contract', 'owner_id', 'user', 'id'),
        ('contract', 'quotation_id', 'quotation', 'id'),
        ('contract', 'opportunity_id', 'opportunity', 'id'),
        ('contract_payment', 'contract_id', 'contract', 'id'),
        ('contract_payment', 'customer_id', 'customer', 'id'),
        ('contract_payment', 'owner_id', 'user', 'id'),
        ('cost_profit', 'owner_id', 'user', 'id'),
        ('cost_profit', 'contract_id', 'contract', 'id'),
        ('customer', 'owner_id', 'user', 'id'),
        ('customer', 'create_by', 'user', 'id'),
        ('delivery', 'contract_id', 'contract', 'id'),
        ('delivery', 'customer_id', 'customer', 'id'),
        ('delivery', 'owner_id', 'user', 'id'),
        ('delivery_item', 'delivery_id', 'delivery', 'id'),
        ('delivery_item', 'product_id', 'product', 'id'),
        ('follow_up', 'customer_id', 'customer', 'id'),
        ('follow_up', 'contract_id', 'contract', 'id'),
        ('follow_up', 'follow_person', 'user', 'id'),
        ('lead', 'owner_id', 'user', 'id'),
        ('lead', 'customer_id', 'customer', 'id'),
        ('notification_log', 'user_id', 'user', 'id'),
        ('operation_log', 'user_id', 'user', 'id'),
        ('opportunity', 'customer_id', 'customer', 'id'),
        ('opportunity', 'owner_id', 'user', 'id'),
        ('opportunity', 'quotation_id', 'quotation', 'id'),
        ('performance', 'owner_id', 'user', 'id'),
        ('quotation', 'customer_id', 'customer', 'id'),
        ('quotation', 'owner_id', 'user', 'id'),
        ('quotation', 'opportunity_id', 'opportunity', 'id'),
        ('quotation', 'contract_id', 'contract', 'id'),
        ('quotation_item', 'quotation_id', 'quotation', 'id'),
        ('quotation_item', 'product_id', 'product', 'id'),
        ('reminder', 'owner_id', 'user', 'id'),
        ('renewal', 'contract_id', 'contract', 'id'),
        ('renewal', 'customer_id', 'customer', 'id'),
        ('renewal', 'owner_id', 'user', 'id'),
        ('sea_customer', 'last_owner_id', 'user', 'id'),
    ]
    for table, col, ref_table, ref_col in foreign_keys:
        try:
            fk_name = f"fk_{table}_{col}"
            conn.execute(sa.text(
                f"ALTER TABLE `{table}` ADD CONSTRAINT `{fk_name}` "
                f"FOREIGN KEY (`{col}`) REFERENCES `{ref_table}`(`{ref_col}`)"
            ))
        except Exception:
            pass


def downgrade() -> None:
    conn = op.get_bind()
    foreign_keys = [
        ('approval_node', 'fk_approval_node_request_id'),
        ('approval_node', 'fk_approval_node_approver_id'),
        ('approval_request', 'fk_approval_request_requester_id'),
        ('contract', 'fk_contract_customer_id'),
        ('contract', 'fk_contract_owner_id'),
        ('contract', 'fk_contract_quotation_id'),
        ('contract', 'fk_contract_opportunity_id'),
        ('contract_payment', 'fk_contract_payment_contract_id'),
        ('contract_payment', 'fk_contract_payment_customer_id'),
        ('contract_payment', 'fk_contract_payment_owner_id'),
        ('cost_profit', 'fk_cost_profit_owner_id'),
        ('cost_profit', 'fk_cost_profit_contract_id'),
        ('customer', 'fk_customer_owner_id'),
        ('customer', 'fk_customer_create_by'),
        ('delivery', 'fk_delivery_contract_id'),
        ('delivery', 'fk_delivery_customer_id'),
        ('delivery', 'fk_delivery_owner_id'),
        ('delivery_item', 'fk_delivery_item_delivery_id'),
        ('delivery_item', 'fk_delivery_item_product_id'),
        ('follow_up', 'fk_follow_up_customer_id'),
        ('follow_up', 'fk_follow_up_contract_id'),
        ('follow_up', 'fk_follow_up_follow_person'),
        ('lead', 'fk_lead_owner_id'),
        ('lead', 'fk_lead_customer_id'),
        ('notification_log', 'fk_notification_log_user_id'),
        ('operation_log', 'fk_operation_log_user_id'),
        ('opportunity', 'fk_opportunity_customer_id'),
        ('opportunity', 'fk_opportunity_owner_id'),
        ('opportunity', 'fk_opportunity_quotation_id'),
        ('performance', 'fk_performance_owner_id'),
        ('quotation', 'fk_quotation_customer_id'),
        ('quotation', 'fk_quotation_owner_id'),
        ('quotation', 'fk_quotation_opportunity_id'),
        ('quotation', 'fk_quotation_contract_id'),
        ('quotation_item', 'fk_quotation_item_quotation_id'),
        ('quotation_item', 'fk_quotation_item_product_id'),
        ('reminder', 'fk_reminder_owner_id'),
        ('renewal', 'fk_renewal_contract_id'),
        ('renewal', 'fk_renewal_customer_id'),
        ('renewal', 'fk_renewal_owner_id'),
        ('sea_customer', 'fk_sea_customer_last_owner_id'),
    ]
    for table, fk_name in foreign_keys:
        try:
            conn.execute(sa.text(f"ALTER TABLE `{table}` DROP FOREIGN KEY `{fk_name}`"))
        except Exception:
            pass
