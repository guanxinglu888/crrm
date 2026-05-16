from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from contextlib import asynccontextmanager
import logging
from app.core.config import settings
from app.core.log_middleware import OperationLogMiddleware
from app.core.performance_monitor import PerformanceMonitorMiddleware
from app.core.exceptions import exception_handler
from app.core.logging_config import setup_logging

# 初始化日志系统（必须在其他模块导入前执行）
setup_logging(
    log_level="DEBUG" if settings.is_debug_mode else "INFO",
    log_file="./logs/app.log",
    console_output=True
)
from app.api.v1 import customer, auth, lead, opportunity, contract, delivery_followup, mobile, performance_cost
from app.api.v1 import quotation, product, follow_record, map_location, excel_import, workflow
from app.api.v1 import approval, analytics, integration, wechat, backup, system_log, sea_customer, dashboard, search, operation_log
from app.api.v1 import code_rule, user, print_template, dashboard_charts, customer_360, notification
from app.api.v1 import workflow_config, schedule, task, knowledge, followup_plan, competitor, message
from app.api.v1 import sales_target, inventory, customer_recommend, approval_workflow, system_config, renewal
from app.api.v1 import commission_rule, product_category, report_config, permission, ticket, lifecycle, renewal_alert
from app.api.v1 import customer_field_config
from app.api.v1 import data_cleanup
from app.api.v1 import workflow_suggest
from app.api.v1 import workflow_rule_config

# ===== 增强版API路由导入 =====
from app.api.v1 import report
from app.api.v1.system_team import system_router, team_router

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时：初始化定时任务调度器
    from app.tasks.scheduler import start_scheduler
    scheduler = start_scheduler()
    
    print("\n" + "=" * 60)
    print("[OK] CRM系统启动成功")
    print(f"[INFO] 版本: {settings.APP_VERSION}")
    print(f"[INFO] 环境: {settings.ENVIRONMENT}")
    print(f"[INFO] 调试模式: {'开启' if settings.is_debug_mode else '关闭'}")
    print(f"[INFO] 定时任务调度器已启动")
    
    if settings.is_production:
        print("[SECURITY] 生产环境安全配置已启用")
        print("[SECURITY] - API文档端点已禁用")
        print("[SECURITY] - 安全响应头已启用")
        print("[SECURITY] - Host验证已启用")
    
    print("=" * 60 + "\n")
    
    yield
    
    # 关闭时：停止调度器
    from app.tasks.scheduler import stop_scheduler
    stop_scheduler()
    print("[STOP] CRM系统已关闭")


class CleanQueryMiddleware(BaseHTTPMiddleware):
    """查询参数清理中间件"""
    async def dispatch(self, request: Request, call_next):
        qs = request.url.query
        if qs:
            cleaned = []
            for param in qs.split('&'):
                if '=' in param:
                    key, value = param.split('=', 1)
                    if value and value != 'null' and value != 'undefined':
                        cleaned.append(f'{key}={value}')
                elif param:
                    cleaned.append(param)
            request.scope['query_string'] = '&'.join(cleaned).encode('utf-8')
        return await call_next(request)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """安全响应头中间件 (修复M-001)"""
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        
        # 防止MIME类型嗅探
        response.headers["X-Content-Type-Options"] = "nosniff"
        
        # 防止点击劫持
        response.headers["X-Frame-Options"] = "DENY"
        
        # XSS保护（已废弃但仍有兼容性价值）
        response.headers["X-XSS-Protection"] = "1; mode=block"
        
        # 控制Referer头泄露
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        # 限制浏览器功能权限
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        
        # 内容安全策略（基础版本，可根据需要扩展）
        if not settings.is_debug_mode:
            response.headers["Content-Security-Policy"] = "default-src 'self'"
        
        return response


# 创建FastAPI应用实例
# 安全加固：生产环境禁用API文档 (修复H-001)
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    docs_url="/docs" if settings.is_debug_mode else None,      # 仅开发环境
    redoc_url="/redoc" if settings.is_debug_mode else None,     # 仅开发环境
    openapi_url="/openapi.json" if settings.is_debug_mode else None,  # 仅开发环境
    lifespan=lifespan
)

# Host头部验证中间件 (修复H-004补充)
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", "*"] if not settings.is_production 
                  else [host.replace("http://", "").replace("https://", "") for host in settings.ALLOWED_HOSTS]
)

# CORS中间件 - 安全加固版本 (修复C-003)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,  # 使用配置的白名单，不再使用通配符+凭据
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],  # 明确指定允许的方法
    allow_headers=[
        "Authorization",
        "Content-Type",
        "Accept",
        "X-Requested-With"
    ],  # 明确指定的请求头，避免 *
)

# 安全响应头中间件 (修复M-001)
app.add_middleware(SecurityHeadersMiddleware)

# 查询参数清理中间件
app.add_middleware(CleanQueryMiddleware)

# 性能监控中间件
app.add_middleware(PerformanceMonitorMiddleware)

# 注册全局异常处理器（必须在 OperationLogMiddleware 包装之前）
from fastapi.exceptions import RequestValidationError
from app.core.exceptions import exception_handler
app.add_exception_handler(RequestValidationError, exception_handler)
app.add_exception_handler(Exception, exception_handler)

# 注册路由
app.include_router(auth.router)
app.include_router(customer.router)
app.include_router(lead.router)
app.include_router(opportunity.router)
app.include_router(contract.router)
app.include_router(delivery_followup.delivery_router)
app.include_router(delivery_followup.followup_router)
app.include_router(renewal.router)
app.include_router(mobile.router)
app.include_router(performance_cost.performance_router)
app.include_router(performance_cost.cost_profit_router)
app.include_router(performance_cost.reminder_router)
app.include_router(quotation.router)
app.include_router(product.router)
app.include_router(workflow.router)
app.include_router(follow_record.router)
app.include_router(map_location.router)
app.include_router(excel_import.router)
app.include_router(approval.router)
app.include_router(analytics.router)
app.include_router(integration.router)
app.include_router(wechat.router)
app.include_router(backup.router)
app.include_router(system_log.router)
app.include_router(sea_customer.router)
app.include_router(dashboard.router)
app.include_router(search.router)
app.include_router(operation_log.router)

# 新增模块路由
app.include_router(code_rule.router)
app.include_router(user.router)
app.include_router(print_template.router)
app.include_router(dashboard_charts.router)
app.include_router(customer_360.router)
app.include_router(notification.router)
app.include_router(workflow_config.router)
app.include_router(schedule.router)
app.include_router(task.router)
app.include_router(knowledge.router)
app.include_router(followup_plan.router)
app.include_router(competitor.router)
app.include_router(message.router)
app.include_router(sales_target.router)
app.include_router(inventory.router)
app.include_router(customer_recommend.router)
app.include_router(approval_workflow.router)
app.include_router(system_config.router)
app.include_router(commission_rule.router)
app.include_router(product_category.router)
app.include_router(report_config.router)
app.include_router(permission.router)
app.include_router(ticket.router)
app.include_router(lifecycle.router)
app.include_router(renewal_alert.router)
app.include_router(customer_field_config.router)
app.include_router(data_cleanup.router)
app.include_router(workflow_suggest.router)
app.include_router(workflow_rule_config.router)

# ===== 其他API路由注册 =====
app.include_router(report.router)
app.include_router(system_router)
app.include_router(team_router)

# 推送通知模块
from app.api.v1 import push_notification
app.include_router(push_notification.router)

# 移动端认证API模块
from app.api.v1 import mobile_auth
app.include_router(mobile_auth.router)

# WebSocket 通知模块
from app.api.v1.websocket import router as websocket_router
app.include_router(websocket_router)


@app.get("/")
def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "status": "running"
    }


@app.get("/health")
def health_check():
    """健康检查端点"""
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
        "debug": settings.is_debug_mode
    }

# 操作日志中间件 - 纯ASGI中间件，避免BaseHTTPMiddleware与SQLAlchemy事务冲突
# 必须放在最后，包装整个app
app = OperationLogMiddleware(app)
