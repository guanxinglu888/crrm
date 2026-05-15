"""
CRM系统测试数据插入脚本
创建时间: 2026-05-14
说明: 为各功能模块添加少量测试数据
"""

import sys
sys.path.insert(0, 'd:/ys/crrm/crm-backend')

from datetime import datetime, timedelta
from sqlalchemy import text
from app.core.database import engine

def execute_sql(sql, params=None):
    """执行SQL语句"""
    with engine.connect() as conn:
        if params:
            result = conn.execute(text(sql), params)
        else:
            result = conn.execute(text(sql))
        conn.commit()
        return result

def insert_test_data():
    """插入测试数据"""
    print("=" * 60)
    print("CRM系统测试数据插入")
    print("=" * 60)

    now = datetime.now()

    # 1. 插入线索数据 (lead是MySQL保留字，需要用反引号)
    print("\n1. 插入线索数据...")
    sources = ['官网', '展会', '朋友推荐', '网络搜索', '电话营销']
    levels = ['A', 'B', 'C', 'D']
    for i in range(1, 11):
        sql = """
            INSERT INTO `lead` (company_name, contact_person, phone, email, source, level, status, owner_id, create_time, update_time)
            VALUES (:company_name, :contact_person, :phone, :email, :source, :level, :status, :owner_id, :create_time, :update_time)
        """
        execute_sql(sql, {
            'company_name': f'公司-{i}',
            'contact_person': f'联系人-{i}',
            'phone': f'138{i:08d}',
            'email': f'contact{i}@company{i}.com',
            'source': sources[i % len(sources)],
            'level': levels[i % len(levels)],
            'status': i % 4,
            'owner_id': 1,
            'create_time': now - timedelta(days=i*3),
            'update_time': now
        })
    print("   线索数据插入完成 (10条)")

    # 2. 插入商机数据
    print("\n2. 插入商机数据...")
    stages = ['需求确认', '方案报价', '谈判审核', '赢单', '输单']
    probabilities = [10, 30, 50, 80, 100]
    for i in range(1, 11):
        sql = """
            INSERT INTO opportunity (name, customer_id, amount, stage, probability, expected_close_date, owner_id, status, create_time, update_time)
            VALUES (:name, :customer_id, :amount, :stage, :probability, :expected_close_date, :owner_id, :status, :create_time, :update_time)
        """
        execute_sql(sql, {
            'name': f'商机-{i}',
            'customer_id': (i % 10) + 1,
            'amount': i * 50000 + 10000,
            'stage': stages[i % len(stages)],
            'probability': probabilities[i % len(probabilities)],
            'expected_close_date': now + timedelta(days=i*7),
            'owner_id': 1,
            'status': i % 3,
            'create_time': now - timedelta(days=i*5),
            'update_time': now
        })
    print("   商机数据插入完成 (10条)")

    # 3. 插入合同数据
    print("\n3. 插入合同数据...")
    contract_types = ['销售', '服务', '采购']
    statuses = [0, 1, 2, 3]
    for i in range(1, 6):
        sql = """
            INSERT INTO contract (contract_no, contract_name, customer_id, contract_type, total_amount, start_date, end_date, owner_id, status, sign_date, create_time, update_time)
            VALUES (:contract_no, :contract_name, :customer_id, :contract_type, :total_amount, :start_date, :end_date, :owner_id, :status, :sign_date, :create_time, :update_time)
        """
        execute_sql(sql, {
            'contract_no': f'HT2026{i:04d}',
            'contract_name': f'合同-{i}',
            'customer_id': (i % 10) + 1,
            'contract_type': contract_types[i % len(contract_types)],
            'total_amount': i * 80000 + 20000,
            'start_date': now - timedelta(days=i*10),
            'end_date': now + timedelta(days=365*i),
            'owner_id': 1,
            'status': statuses[i % len(statuses)],
            'sign_date': now - timedelta(days=i*10),
            'create_time': now - timedelta(days=i*10),
            'update_time': now
        })
    print("   合同数据插入完成 (5条)")

    # 4. 插入客户回访数据
    print("\n4. 插入客户回访数据...")
    follow_types = ['电话', '上门', '邮件', '微信']
    satisfactions = [3, 4, 5]
    for i in range(1, 6):
        sql = """
            INSERT INTO follow_up (customer_id, follow_type, follow_time, follow_person, content, feedback, satisfaction, status, create_time, update_time)
            VALUES (:customer_id, :follow_type, :follow_time, :follow_person, :content, :feedback, :satisfaction, :status, :create_time, :update_time)
        """
        execute_sql(sql, {
            'customer_id': (i % 10) + 1,
            'follow_type': follow_types[i % len(follow_types)],
            'follow_time': now - timedelta(days=i*5),
            'follow_person': 1,
            'content': f'回访内容-{i}，了解客户需求变化和产品使用情况',
            'feedback': f'客户反馈-{i}',
            'satisfaction': satisfactions[i % len(satisfactions)],
            'status': i % 3,
            'create_time': now - timedelta(days=i*5),
            'update_time': now
        })
    print("   回访数据插入完成 (5条)")

    # 5. 插入工单数据
    print("\n5. 插入工单数据...")
    ticket_types = ['question', 'bug', 'feature', 'request', 'complaint']
    priorities = ['low', 'normal', 'high', 'urgent']
    ticket_statuses = ['new', 'in_progress', 'waiting_customer', 'resolved', 'closed']
    for i in range(1, 6):
        sql = """
            INSERT INTO ticket (title, description, ticket_type, priority, status, customer_id, customer_name, contact_name, contact_phone, assignee_id, creator_id, department, source, create_time, update_time)
            VALUES (:title, :description, :ticket_type, :priority, :status, :customer_id, :customer_name, :contact_name, :contact_phone, :assignee_id, :creator_id, :department, :source, :create_time, :update_time)
        """
        execute_sql(sql, {
            'title': f'工单标题-{i}',
            'description': f'工单描述-{i}，客户反馈的问题详情及处理过程',
            'ticket_type': ticket_types[i % len(ticket_types)],
            'priority': priorities[i % len(priorities)],
            'status': ticket_statuses[i % len(ticket_statuses)],
            'customer_id': (i % 10) + 1,
            'customer_name': f'客户-{i}',
            'contact_name': f'联系人-{i}',
            'contact_phone': f'139{i:08d}',
            'assignee_id': 1,
            'creator_id': 1,
            'department': '客服部',
            'source': 'web',
            'create_time': now - timedelta(days=i*3),
            'update_time': now
        })
    print("   工单数据插入完成 (5条)")

    # 6. 插入任务数据
    print("\n6. 插入任务数据...")
    task_types = ['normal', 'call', 'meeting', 'visit']
    task_priorities = ['low', 'medium', 'high']
    task_statuses = [0, 1, 2, 3]
    for i in range(1, 11):
        sql = """
            INSERT INTO task (title, content, task_type, priority, status, owner_id, assignee_id, due_date, related_type, related_id, create_time, update_time)
            VALUES (:title, :content, :task_type, :priority, :status, :owner_id, :assignee_id, :due_date, :related_type, :related_id, :create_time, :update_time)
        """
        execute_sql(sql, {
            'title': f'任务-{i}',
            'content': f'任务内容-{i}，需要完成的工作内容及验收标准',
            'task_type': task_types[i % len(task_types)],
            'priority': task_priorities[i % len(task_priorities)],
            'status': task_statuses[i % len(task_statuses)],
            'owner_id': 1,
            'assignee_id': 1,
            'due_date': now + timedelta(days=i*3),
            'related_type': 'customer',
            'related_id': (i % 10) + 1,
            'create_time': now - timedelta(days=i*2),
            'update_time': now
        })
    print("   任务数据插入完成 (10条)")

    # 7. 插入日程提醒数据
    print("\n7. 插入日程提醒数据...")
    reminder_types = ['contract', 'follow_up', 'task', 'meeting']
    reminder_statuses = [0, 1, 2]
    for i in range(1, 6):
        sql = """
            INSERT INTO reminder (title, content, reminder_type, reminder_time, status, owner_id, related_type, related_id, create_time, update_time)
            VALUES (:title, :content, :reminder_type, :reminder_time, :status, :owner_id, :related_type, :related_id, :create_time, :update_time)
        """
        execute_sql(sql, {
            'title': f'提醒-{i}',
            'content': f'提醒内容-{i}，需要处理的事项提醒',
            'reminder_type': reminder_types[i % len(reminder_types)],
            'reminder_time': now + timedelta(hours=i*24),
            'status': reminder_statuses[i % len(reminder_statuses)],
            'owner_id': 1,
            'related_type': 'customer',
            'related_id': (i % 10) + 1,
            'create_time': now,
            'update_time': now
        })
    print("   提醒数据插入完成 (5条)")

    # 8. 插入审批请求数据
    print("\n8. 插入审批请求数据...")
    request_types = ['quotation', 'contract', 'discount', 'refund']
    approval_statuses = [0, 1, 2]
    for i in range(1, 4):
        sql = """
            INSERT INTO approval_request (title, content, request_type, requester_id, status, create_time, update_time)
            VALUES (:title, :content, :request_type, :requester_id, :status, :create_time, :update_time)
        """
        execute_sql(sql, {
            'title': f'审批-{i}',
            'content': f'审批内容-{i}，详细说明审批事项及原因',
            'request_type': request_types[i % len(request_types)],
            'requester_id': 1,
            'status': approval_statuses[i % len(approval_statuses)],
            'create_time': now - timedelta(days=i*2),
            'update_time': now
        })
    print("   审批数据插入完成 (3条)")

    # 9. 插入提成规则数据
    print("\n9. 插入提成规则数据...")
    rule_types = ['fixed_rate', 'tiered', 'fixed_amount']
    for i in range(1, 4):
        sql = """
            INSERT INTO commission_rule (name, rule_type, commission_value, scope, status, remark, created_at, updated_at)
            VALUES (:name, :rule_type, :commission_value, :scope, :status, :remark, :created_at, :updated_at)
        """
        execute_sql(sql, {
            'name': f'提成规则-{i}',
            'rule_type': rule_types[i % len(rule_types)],
            'commission_value': 5 + i * 2,
            'scope': 'all',
            'status': 1,
            'remark': f'提成规则说明-{i}',
            'created_at': now,
            'updated_at': now
        })
    print("   提成规则数据插入完成 (3条)")

    # 10. 验证数据
    print("\n" + "=" * 60)
    print("验证数据插入结果:")
    print("=" * 60)

    tables = [
        ('`lead`', '线索'),
        ('opportunity', '商机'),
        ('contract', '合同'),
        ('follow_up', '回访'),
        ('ticket', '工单'),
        ('task', '任务'),
        ('reminder', '提醒'),
        ('approval_request', '审批'),
        ('commission_rule', '提成规则')
    ]
    for table, name in tables:
        try:
            result = execute_sql(f"SELECT COUNT(*) as cnt FROM {table}")
            count = result.fetchone()[0]
            print(f"   {name}({table}): {count}条")
        except Exception as e:
            print(f"   {name}({table}): 查询失败 - {str(e)[:50]}")

    print("\n" + "=" * 60)
    print("测试数据插入完成!")
    print("=" * 60)

if __name__ == "__main__":
    try:
        insert_test_data()
    except Exception as e:
        print(f"\n错误: {str(e)}")
        import traceback
        traceback.print_exc()
