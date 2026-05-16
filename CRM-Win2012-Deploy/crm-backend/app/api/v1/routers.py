from fastapi import APIRouter
from .quotation import router as quotation_router
from .product import router as product_router
from .product_category import router as product_category_router
from .follow_record import router as follow_record_router
from .map_location import router as map_router
from .excel_import import router as excel_router
from .workflow import router as workflow_router
from .workflow_config import router as workflow_config_router
from .schedule import router as schedule_router
from .code_rule import router as code_rule_router
from .user import router as user_router
from .print_template import router as print_router
from .dashboard_charts import router as dashboard_router
from .dashboard import router as dashboard_basic_router
from .system_team import system_router, team_router
from .customer_360 import router as customer_360_router
from .notification import router as notification_router
from .task import router as task_router
from .knowledge import router as knowledge_router
from .followup_plan import router as followup_plan_router
from .competitor import router as competitor_router
from .message import router as message_router
from .sales_target import router as sales_target_router
from .inventory import router as inventory_router
from .customer_recommend import router as customer_recommend_router
from .approval_workflow import router as approval_workflow_router
from .analytics import router as analytics_router
from .system_config import router as system_config_router
from .performance_cost import router as performance_cost_router
from .commission_rule import router as commission_rule_router
from .renewal import router as renewal_router
from .report_config import router as report_config_router

# ===== 增强版API路由导入 =====
from .lead_enhanced import router as lead_enhanced_router
from .opportunity_enhanced import router as opportunity_enhanced_router
from .contract_enhanced import router as contract_enhanced_router
from .delivery_enhanced import router as delivery_enhanced_router
from .followup_enhanced import router as followup_enhanced_router
from .renewal_enhanced import router as renewal_enhanced_router
from .quotation_enhanced import router as quotation_enhanced_router
from .reminder_enhanced import router as reminder_enhanced_router

router = APIRouter()
router.include_router(quotation_router)
router.include_router(product_router)
router.include_router(product_category_router)
router.include_router(workflow_router)
router.include_router(workflow_config_router)
router.include_router(schedule_router)
router.include_router(code_rule_router)
router.include_router(user_router)
router.include_router(print_router)
router.include_router(dashboard_router)
router.include_router(dashboard_basic_router)
router.include_router(system_router)
router.include_router(team_router)
router.include_router(customer_360_router)
router.include_router(notification_router)
router.include_router(follow_record_router)
router.include_router(map_router)
router.include_router(excel_router)
router.include_router(task_router)
router.include_router(knowledge_router)
router.include_router(followup_plan_router)
router.include_router(competitor_router)
router.include_router(message_router)
router.include_router(sales_target_router)
router.include_router(inventory_router)
router.include_router(customer_recommend_router)
router.include_router(approval_workflow_router)
router.include_router(analytics_router)
router.include_router(system_config_router)
router.include_router(performance_cost_router)
router.include_router(commission_rule_router)
router.include_router(renewal_router)
router.include_router(report_config_router)

# ===== 增强版API路由注册 =====
router.include_router(lead_enhanced_router, prefix="", tags=["线索管理增强"])
router.include_router(opportunity_enhanced_router, prefix="", tags=["商机管理增强"])
router.include_router(contract_enhanced_router, prefix="", tags=["合同管理增强"])
router.include_router(delivery_enhanced_router, prefix="", tags=["交付管理增强"])
router.include_router(followup_enhanced_router, prefix="", tags=["回访跟进增强"])
router.include_router(renewal_enhanced_router, prefix="", tags=["续费管理增强"])
router.include_router(quotation_enhanced_router, prefix="", tags=["报价管理增强"])
router.include_router(reminder_enhanced_router, prefix="", tags=["日程提醒增强"])
