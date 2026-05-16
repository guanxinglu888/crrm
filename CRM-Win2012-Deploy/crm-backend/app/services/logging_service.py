"""
CRM智能日志系统
提供结构化、分层、追踪式的日志服务

功能：
1. 四级日志：业务/系统/安全/性能
2. 完整调用链路追踪（Trace ID）
3. 敏感信息自动脱敏
4. 日志归档和智能分析
5. 友好的日志输出格式
"""

import time
import json
import logging
from datetime import datetime, timedelta
from typing import Any, Dict, Optional, List
from functools import wraps
from contextvars import ContextVar
import traceback
import uuid
from sqlalchemy.orm import Session


trace_id_var: ContextVar[str] = ContextVar('trace_id', default='')
span_id_var: ContextVar[str] = ContextVar('span_id', default='')


class LogLevel:
    """日志级别枚举"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"
    BUSINESS = "BUSINESS"  # 业务日志专用
    SECURITY = "SECURITY"  # 安全日志专用
    PERFORMANCE = "PERFORMANCE"  # 性能日志专用


class LogCategory:
    """日志分类"""
    BUSINESS = "business"  # 业务操作
    SYSTEM = "system"  # 系统运行
    SECURITY = "security"  # 安全审计
    PERFORMANCE = "performance"  # 性能监控
    API = "api"  # API调用
    WORKFLOW = "workflow"  # 工作流执行
    NOTIFICATION = "notification"  # 通知发送
    DATA = "data"  # 数据操作


class CRMFormatter(logging.Formatter):
    """
    智能日志格式化器
    
    根据日志级别自动添加emoji和颜色
    """
    
    EMOJI_MAP = {
        LogLevel.DEBUG: "🔍",
        LogLevel.INFO: "✅",
        LogLevel.WARNING: "⚠️",
        LogLevel.ERROR: "❌",
        LogLevel.CRITICAL: "🚨",
        LogLevel.BUSINESS: "📋",
        LogLevel.SECURITY: "🔐",
        LogLevel.PERFORMANCE: "⚡",
    }
    
    COLOR_MAP = {
        LogLevel.DEBUG: "\033[36m",      # Cyan
        LogLevel.INFO: "\033[32m",       # Green
        LogLevel.WARNING: "\033[33m",     # Yellow
        LogLevel.ERROR: "\033[31m",       # Red
        LogLevel.CRITICAL: "\033[1;31m",  # Bold Red
        LogLevel.BUSINESS: "\033[35m",     # Magenta
        LogLevel.SECURITY: "\033[34m",    # Blue
        LogLevel.PERFORMANCE: "\033[96m", # Light Cyan
    }
    RESET = "\033[0m"
    
    def format(self, record):
        level = record.levelname
        emoji = self.EMOJI_MAP.get(level, "📝")
        color = self.COLOR_MAP.get(level, "")
        
        record.levelname = f"{color}{level}{self.RESET}"
        record.emoji = emoji
        
        if not hasattr(record, 'category'):
            record.category = 'general'
        if not hasattr(record, 'trace_id'):
            record.trace_id = trace_id_var.get() or '-'
        if not hasattr(record, 'user_id'):
            record.user_id = '-'
        
        return super().format(record)


class CRMJsonFormatter(logging.Formatter):
    """JSON格式日志（用于ELK收集）"""
    
    def format(self, record):
        log_data = {
            "timestamp": datetime.now().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "trace_id": getattr(record, 'trace_id', ''),
            "span_id": getattr(record, 'span_id', ''),
            "category": getattr(record, 'category', 'general'),
            "user_id": getattr(record, 'user_id', None),
        }
        
        if hasattr(record, 'extra_data'):
            log_data['extra'] = record.extra_data
        
        if record.exc_info:
            log_data['exception'] = self.formatException(record.exc_info)
        
        return json.dumps(log_data, ensure_ascii=False)


class CRMLogger:
    """
    CRM智能日志记录器
    
    支持：
    - 自动Trace ID追踪
    - 敏感信息脱敏
    - 分类日志
    - 性能标记
    """
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        self.name = name
    
    def _log(
        self,
        level: str,
        message: str,
        category: str = LogCategory.SYSTEM,
        user_id: Optional[int] = None,
        trace_id: Optional[str] = None,
        extra_data: Optional[Dict] = None,
        exc_info: Optional[Exception] = None
    ):
        """内部日志记录方法"""
        
        extra = {
            'category': category,
            'trace_id': trace_id or trace_id_var.get() or str(uuid.uuid4())[:8],
            'user_id': user_id,
            'extra_data': self._sanitize_data(extra_data) if extra_data else None
        }
        
        record = self.logger.makeRecord(
            self.name,
            getattr(logging, level.upper(), logging.INFO),
            "",
            0,
            message,
            (),
            exc_info
        )
        record.__dict__.update(extra)
        
        self.logger.handle(record)
    
    def _sanitize_data(self, data: Any, depth: int = 0) -> Any:
        """敏感信息脱敏"""
        if depth > 5:
            return "..."
        
        if isinstance(data, dict):
            sanitized = {}
            for key, value in data.items():
                key_lower = key.lower()
                
                if any(s in key_lower for s in ['password', 'token', 'secret', 'key', 'credential']):
                    sanitized[key] = "***脱敏***"
                elif key_lower == 'phone' and isinstance(value, str):
                    sanitized[key] = value[:3] + "****" + value[-4:] if len(value) > 7 else "***"
                elif key_lower == 'email' and isinstance(value, str):
                    parts = value.split('@')
                    sanitized[key] = parts[0][:2] + "***@" + parts[1] if len(parts) == 2 else "***"
                else:
                    sanitized[key] = self._sanitize_data(value, depth + 1)
            
            return sanitized
        
        elif isinstance(data, list):
            return [self._sanitize_data(item, depth + 1) for item in data[:100]]
        
        elif isinstance(data, str) and len(data) > 1000:
            return data[:500] + "...[截断]"
        
        return data
    
    def business(self, message: str, user_id: Optional[int] = None, **kwargs):
        """记录业务操作"""
        self._log(LogLevel.INFO, message, LogCategory.BUSINESS, user_id, **kwargs)
    
    def system(self, message: str, **kwargs):
        """记录系统运行"""
        self._log(LogLevel.INFO, message, LogCategory.SYSTEM, **kwargs)
    
    def security(self, message: str, user_id: Optional[int] = None, **kwargs):
        """记录安全事件"""
        self._log(LogLevel.INFO, message, LogCategory.SECURITY, user_id, **kwargs)
    
    def performance(self, message: str, duration_ms: float = None, **kwargs):
        """记录性能日志"""
        if duration_ms:
            message = f"{message} | ⏱️ {duration_ms:.2f}ms"
        self._log(LogLevel.INFO, message, LogCategory.PERFORMANCE, **kwargs)
    
    def api(self, method: str, path: str, status: int, duration_ms: float, user_id: Optional[int] = None, **kwargs):
        """记录API调用"""
        status_icon = "✅" if status < 400 else "❌"
        message = f"{status_icon} {method} {path} | {status} | {duration_ms:.2f}ms"
        self._log(LogLevel.INFO, message, LogCategory.API, user_id, **kwargs)
    
    def workflow(self, workflow_type: str, entity_type: str, entity_id: int, action: str, success: bool = True, **kwargs):
        """记录工作流执行"""
        status = "✅ 成功" if success else "❌ 失败"
        message = f"🔄 {workflow_type} | {entity_type}:{entity_id} | {action} | {status}"
        self._log(LogLevel.INFO, message, LogCategory.WORKFLOW, **kwargs)
    
    def warning(self, message: str, **kwargs):
        """警告"""
        self._log(LogLevel.WARNING, message, **kwargs)
    
    def error(self, message: str, exc: Exception = None, **kwargs):
        """错误"""
        self._log(LogLevel.ERROR, message, exc_info=exc, **kwargs)
    
    def critical(self, message: str, exc: Exception = None, **kwargs):
        """严重错误"""
        self._log(LogLevel.CRITICAL, message, exc_info=exc, **kwargs)
    
    def debug(self, message: str, **kwargs):
        """调试"""
        self._log(LogLevel.DEBUG, message, **kwargs)


def get_logger(name: str = "crm") -> CRMLogger:
    """获取CRM日志记录器"""
    return CRMLogger(name)


class OperationLogService:
    """
    操作日志服务
    
    专门记录用户操作到数据库
    """
    
    @staticmethod
    def log_operation(
        db: Session,
        user_id: Optional[int],
        username: Optional[str],
        operation: str,
        module: str,
        entity_type: str = "",
        entity_id: Optional[int] = None,
        method: str = "",
        path: str = "",
        ip: str = "",
        request_data: Any = None,
        response_data: Any = None,
        status_code: int = 200,
        execution_time_ms: float = 0,
        error_message: str = "",
        error_trace: str = "",
        extra_info: Dict = None
    ):
        """
        记录操作日志到数据库
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            username: 用户名
            operation: 操作名称
            module: 模块名称
            entity_type: 实体类型
            entity_id: 实体ID
            method: HTTP方法
            path: 请求路径
            ip: IP地址
            request_data: 请求数据
            response_data: 响应数据
            status_code: HTTP状态码
            execution_time_ms: 执行时间(毫秒)
            error_message: 错误信息
            error_trace: 错误堆栈
            extra_info: 额外信息
        """
        try:
            from app.models import OperationLog
            
            # 生成Trace ID
            trace_id = str(uuid.uuid4())[:8]
            
            # 脱敏敏感数据
            if request_data and isinstance(request_data, str):
                request_data = CRMLogger("")._sanitize_data(request_data)
            
            if response_data and isinstance(response_data, str):
                response_data = CRMLogger("")._sanitize_data(response_data)
            
            # 判断状态（1=成功, 0=失败）
            log_status = 1 if status_code < 400 else 0
            
            # 生成友好的操作描述
            operation_desc = OperationLogService._generate_operation_desc(
                operation, module, method, path, entity_type, status_code
            )
            
            log = OperationLog(
                user_id=user_id,
                username=username,
                operation=operation,
                method=method,
                path=path,
                ip=ip,
                request_data=str(request_data)[:2000] if request_data else "",
                response_data=str(response_data)[:2000] if response_data else "",
                status=log_status,
                execution_time=execution_time_ms,
                error_message=error_message[:500] if error_message else "",
                error_trace=error_trace[:1000] if error_trace else "",
                remark=json.dumps(extra_info, ensure_ascii=False)[:500] if extra_info else ""
            )
            
            db.add(log)
            db.commit()
            
            return True
            
        except Exception as e:
            logging.getLogger("crm").error(f"记录操作日志失败: {e}")
            return False
    
    @staticmethod
    def _generate_operation_desc(
        operation: str,
        module: str,
        method: str,
        path: str,
        entity_type: str,
        status_code: int
    ) -> str:
        """生成友好的操作描述"""
        action_map = {
            'POST': '创建',
            'PUT': '更新',
            'PATCH': '修改',
            'DELETE': '删除',
            'GET': '查看',
        }
        
        action = action_map.get(method, operation)
        status = "成功" if status_code < 400 else "失败"
        
        if entity_type:
            return f"{action}了{entity_type} {status}"
        elif module:
            return f"{module}_{action} {status}"
        else:
            return f"{method} {path} {status}"


class BusinessLogService:
    """
    业务日志服务
    
    专门记录业务事件到数据库
    """
    
    @staticmethod
    def log_business_event(
        db: Session,
        event_type: str,
        event_category: str,
        user_id: int,
        entity_type: str,
        entity_id: int,
        title: str,
        description: str = "",
        before_data: Dict = None,
        after_data: Dict = None,
        related_entities: List[Dict] = None,
        metadata: Dict = None
    ):
        """
        记录业务事件
        
        用途：
        - 客户状态变更
        - 合同签订/变更
        - 商机阶段推进
        - 等等...
        """
        try:
            from app.models import BusinessEventLog
            
            log = BusinessEventLog(
                event_type=event_type,
                event_category=event_category,
                user_id=user_id,
                entity_type=entity_type,
                entity_id=entity_id,
                title=title,
                description=description,
                before_data=json.dumps(before_data, ensure_ascii=False) if before_data else None,
                after_data=json.dumps(after_data, ensure_ascii=False) if after_data else None,
                related_entities=json.dumps(related_entities, ensure_ascii=False) if related_entities else None,
                metadata=json.dumps(metadata, ensure_ascii=False) if metadata else None,
                created_at=datetime.now()
            )
            
            db.add(log)
            db.commit()
            
        except Exception as e:
            logging.getLogger("crm").error(f"记录业务日志失败: {e}")


def log_performance(
    operation: str,
    duration_ms: float,
    threshold_ms: float = 1000,
    extra_info: Dict = None
):
    """
    性能日志装饰器
    
    自动记录函数执行时间和性能警告
    
    使用示例:
        @log_performance("获取客户列表", threshold_ms=500)
        def get_customers():
            ...
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            logger = get_logger(f"perf.{func.__module__}.{func.__name__}")
            
            start = time.time()
            try:
                result = func(*args, **kwargs)
                duration = (time.time() - start) * 1000
                
                if duration > threshold_ms:
                    logger.warning(
                        f"⚠️ 慢操作: {operation} 耗时 {duration:.2f}ms (阈值: {threshold_ms}ms)",
                        extra_data=extra_info
                    )
                else:
                    logger.performance(f"{operation}", duration)
                
                return result
                
            except Exception as e:
                duration = (time.time() - start) * 1000
                logger.error(f"{operation} 执行失败 ({duration:.2f}ms)", exc=e)
                raise
        
        return wrapper
    return decorator


def log_business_action(
    module: str,
    entity_type: str,
    action: str
):
    """
    业务日志装饰器
    
    自动记录业务操作到数据库
    
    使用示例:
        @log_business_action("customer", "客户", "新建")
        def create_customer(data):
            ...
    """
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            from app.core.database import SessionLocal
            logger = get_logger(f"business.{module}")
            
            db = SessionLocal()
            try:
                result = await func(*args, **kwargs)
                
                # 从参数中提取entity_id（假设是第一个参数或kwargs中的id）
                entity_id = kwargs.get('id') or (args[0] if args and isinstance(args[0], int) else None)
                
                BusinessLogService.log_business_event(
                    db=db,
                    event_type=action,
                    event_category=module,
                    user_id=kwargs.get('current_user', {}).get('id') if kwargs.get('current_user') else None,
                    entity_type=entity_type,
                    entity_id=entity_id,
                    title=f"{action}了{entity_type}",
                    description=f"用户{action}了{entity_type}",
                )
                
                logger.business(f"{action}了{entity_type}", user_id=kwargs.get('current_user', {}).get('id'))
                
                return result
                
            except Exception as e:
                logger.error(f"{action}失败: {e}", exc=e)
                raise
            finally:
                db.close()
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            from app.core.database import SessionLocal
            logger = get_logger(f"business.{module}")
            
            db = SessionLocal()
            try:
                result = func(*args, **kwargs)
                
                entity_id = kwargs.get('id') or (args[0] if args and isinstance(args[0], int) else None)
                
                BusinessLogService.log_business_event(
                    db=db,
                    event_type=action,
                    event_category=module,
                    user_id=kwargs.get('current_user', {}).get('id') if kwargs.get('current_user') else None,
                    entity_type=entity_type,
                    entity_id=entity_id,
                    title=f"{action}了{entity_type}",
                )
                
                logger.business(f"{action}了{entity_type}", user_id=kwargs.get('current_user', {}).get('id'))
                
                return result
                
            except Exception as e:
                logger.error(f"{action}失败: {e}", exc=e)
                raise
            finally:
                db.close()
        
        import asyncio
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper


def setup_logger(
    name: str = "crm",
    level: str = "INFO",
    log_file: str = "./logs/crm.log",
    enable_console: bool = True,
    enable_json: bool = False
):
    """
    初始化CRM日志系统
    
    在应用启动时调用一次
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    logger.handlers.clear()
    
    formatter = CRMFormatter(
        fmt='%(asctime)s | %(levelname)s%(emoji)s | [%(category)s] | %(name)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    ) if not enable_json else CRMJsonFormatter()
    
    if log_file:
        from logging.handlers import RotatingFileHandler
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=100 * 1024 * 1024,
            backupCount=10,
            encoding='utf-8'
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    if enable_console:
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    return logger


# 导出
__all__ = [
    'LogLevel',
    'LogCategory',
    'CRMLogger',
    'CRMFormatter',
    'get_logger',
    'OperationLogService',
    'BusinessLogService',
    'log_performance',
    'log_business_action',
    'setup_logger'
]

import os
