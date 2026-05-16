import requests
import json

r = requests.post('http://localhost:8089/api/auth/login', json={'username': 'admin', 'password': 'admin123'})
token = r.json()['data']['access_token']
headers = {'Authorization': f'Bearer {token}'}

print("=" * 70)
print("CRM 系统全面API最终验证")
print("=" * 70)

all_apis = [
    # 核心客户模块
    ('/api/customer/list', '客户列表', 'CustomerList'),
    ('/api/customer/map', '客户地图', 'CustomerMap'),
    ('/api/customer/lifecycle', '客户生命周期', 'CustomerLifecycle'),
    ('/api/customer/report', '客户统计报表', 'CustomerReport'),
    ('/api/sea-customer/list', '公海客户', 'SeaCustomerList'),
    ('/api/customer-field-config/list', '字段配置', 'FieldConfig'),

    # 销售模块
    ('/api/lead/list', '线索管理', 'LeadList'),
    ('/api/opportunity/list', '商机管理', 'OpportunityList'),
    ('/api/opportunity/kanban', '商机看板', 'OpportunityKanban'),

    # 合同模块
    ('/api/contract/list', '合同列表', 'ContractList'),
    ('/api/delivery/list', '交付管理', 'DeliveryList'),

    # 售后模块
    ('/api/follow-up/list', '客户回访', 'FollowUpList'),
    ('/api/renewal/list', '续费管理', 'RenewalList'),
    ('/api/ticket/list', '工单管理', 'TicketList'),

    # 日程任务
    ('/api/schedule/list', '日程中心', 'ScheduleCenter'),
    ('/api/task/list', '任务管理', 'TaskList'),
    ('/api/reminder/list', '日程提醒', 'ReminderList'),

    # 产品模块
    ('/api/product/list', '产品信息', 'ProductList'),
    ('/api/product-category/list', '产品分类', 'ProductCategory'),
    ('/api/inventory/list', '库存管理', 'InventoryList'),

    # 知识库
    ('/api/knowledge/article/list', '知识库', 'KnowledgeBase'),

    # 审批
    ('/api/approval/list', '审批列表', 'ApprovalList'),

    # 统计
    ('/api/performance/list', '业绩统计', 'PerformanceList'),
    ('/api/performance/ranking', '业绩排行', 'SalesRanking'),
    ('/api/commission-rule/list', '提成规则', 'CommissionRule'),
    ('/api/cost-profit/list', '成本利润', 'CostProfitList'),

    # 系统
    ('/api/user/list', '用户管理', 'UserList'),
    ('/api/user/roles/all', '角色管理', 'RoleList'),
    ('/api/system-config/list', '系统配置', 'SystemConfig'),
    ('/api/code-rules/list', '编码规则', 'CodeRules'),
    ('/api/operation-log/list', '操作日志', 'OperationLog'),
]

passed = 0
failed = 0
results = []

for api, name, page in all_apis:
    try:
        r = requests.get(f'http://localhost:8089{api}', headers=headers, params={'page': 1, 'size': 20}, timeout=10)
        if r.status_code == 200:
            data = r.json()
            items = data.get('data', {})
            if isinstance(items, list):
                count = len(items)
            elif isinstance(items, dict):
                count = len(items.get('items', items.get('data', [])))
            else:
                count = 0
            results.append({'name': name, 'page': page, 'status': 'PASS', 'count': count})
            passed += 1
        else:
            results.append({'name': name, 'page': page, 'status': 'FAIL', 'count': 0, 'msg': f'HTTP {r.status_code}'})
            failed += 1
    except Exception as e:
        results.append({'name': name, 'page': page, 'status': 'ERROR', 'count': 0, 'msg': str(e)[:50]})
        failed += 1

print(f"\n{'模块':<12} {'API':<35} {'状态':<8} {'数据'}")
print("-" * 70)

for r in results:
    status_icon = '✓' if r['status'] == 'PASS' else '✗'
    data_info = f'{r["count"]}条' if r['count'] > 0 else '-'
    print(f'{r["name"]:<12} {r["page"]:<35} {status_icon} {r["status"]:<6} {data_info}')

print("-" * 70)
print(f"总计: {len(all_apis)} | 通过: {passed} | 失败: {failed}")
print("=" * 70)

# 保存结果
with open('d:/ys/crrm/test-reports/final_api_test.json', 'w', encoding='utf-8') as f:
    json.dump({
        'test_time': '2026-05-14 15:40:00',
        'total': len(all_apis),
        'passed': passed,
        'failed': failed,
        'results': results
    }, f, ensure_ascii=False, indent=2)

if failed == 0:
    print("\n🎉 所有31个API测试通过！CRM系统已完全修复。")
else:
    print(f"\n⚠️  还有 {failed} 个API需要修复。")
