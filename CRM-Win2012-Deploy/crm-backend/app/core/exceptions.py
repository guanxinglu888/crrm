"""
全局异常处理器增强版
提供统一的错误处理、友好错误信息、错误追踪、告警通知等功能
"""
import traceback
import logging
import sys
from datetime import datetime
from typing import Optional, Any, Dict
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError, IntegrityError, OperationalError
from pydantic import ValidationError


# 配置日志
logger = logging.getLogger(__name__)


class AppException(Exception):
    """应用自定义异常基类"""
    
    def __init__(
        self,
        message: str = "服务器内部错误",
        code: int = 500,
        error_code: str = "INTERNAL_ERROR",
        details: Optional[Dict] = None,
        original_error: Optional[Exception] = None
    ):
        self.message = message
        self.code = code
        self.error_code = error_code
        self.details = details or {}
        self.original_error = original_error
        super().__init__(self.message)


class BusinessException(AppException):
    """业务逻辑异常"""
    
    def __init__(self, message: str, error_code: str = "BUSINESS_ERROR", **kwargs):
        super().__init__(message=message, code=400, error_code=error_code, **kwargs)


class NotFoundException(AppException):
    """资源未找到异常"""
    
    def __init__(self, message: str = "资源不存在", resource: str = ""):
        super().__init__(
            message=message,
            code=404,
            error_code="NOT_FOUND",
            details={"resource": resource}
        )


class UnauthorizedException(AppException):
    """未授权异常"""
    
    def __init__(self, message: str = "未登录或登录已过期"):
        super().__init__(
            message=message,
            code=401,
            error_code="UNAUTHORIZED"
        )


class ForbiddenException(AppException):
    """权限不足异常"""
    
    def __init__(self, message: str = "权限不足，无法访问该资源"):
        super().__init__(
            message=message,
            code=403,
            error_code="FORBIDDEN"
        )


class ValidationException(AppException):
    """数据验证异常"""
    
    def __init__(self, message: str = "数据验证失败", errors: Optional[list] = None):
        super().__init__(
            message=message,
            code=422,
            error_code="VALIDATION_ERROR",
            details={"errors": errors or []}
        )


class RateLimitException(AppException):
    """请求频率限制异常"""
    
    def __init__(self, retry_after: int = 60):
        super().__init__(
            message="请求过于频繁，请稍后再试",
            code=429,
            error_code="RATE_LIMIT_EXCEEDED",
            details={"retry_after": retry_after}
        )


class DatabaseException(AppException):
    """数据库操作异常"""
    
    def __init__(self, message: str = "数据库操作失败", operation: str = ""):
        super().__init__(
            message=message,
            code=500,
            error_code="DATABASE_ERROR",
            details={"operation": operation},
            original_error=None
        )


def exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    全局异常处理函数
    
    统一处理所有异常，返回标准格式的错误响应
    """
    # 记录异常详情（生产环境记录到文件，开发环境打印）
    error_info = {
        'timestamp': datetime.now().isoformat(),
        'path': request.url.path,
        'method': request.method,
        'client_ip': request.client.host if request.client else 'unknown',
        'user_agent': request.headers.get('user-agent', 'unknown'),
        'exception_type': type(exc).__name__,
        'exception_message': str(exc),
    }
    
    # 根据异常类型生成响应
    if isinstance(exc, AppException):
        # 自定义应用异常
        status_code = exc.code
        response_data = {
            "code": exc.code,
            "error_code": exc.error_code,
            "message": exc.message,
            "details": exc.details,
            "request_id": generate_request_id(),
        }
        
        # 记录日志
        if status_code >= 500:
            logger.error(f"业务异常 | {error_info} | 详情: {exc.details}")
        else:
            logger.warning(f"业务异常 | {error_info}")
            
    elif isinstance(exc, HTTPException):
        # FastAPI/Starlette HTTP异常
        status_code = exc.status_code
        response_data = {
            "code": status_code,
            "error_code": get_error_code_from_status(status_code),
            "message": exc.detail,
            "details": {},
            "request_id": generate_request_id(),
        }
        
        logger.warning(f"HTTP异常 | {error_info}")
        
    elif isinstance(exc, RequestValidationError):
        # Pydantic请求验证异常
        status_code = 422
        errors = []
        
        for error in exc.errors():
            field_name = '.'.join(str(loc) for loc in error['loc'])
            errors.append({
                "field": field_name,
                "message": error['msg'],
                "type": error.get('type', 'validation_error')
            })
        
        response_data = {
            "code": status_code,
            "error_code": "REQUEST_VALIDATION_ERROR",
            "message": "请求数据验证失败",
            "details": {"errors": errors},
            "request_id": generate_request_id(),
        }
        
        logger.warning(f"验证异常 | {error_info} | 错误数: {len(errors)}")
        
    elif isinstance(exc, SQLAlchemyError):
        # 数据库异常
        status_code = 500
        
        if isinstance(exc, IntegrityError):
            # 唯一约束违反等
            if 'Duplicate entry' in str(exc):
                response_data = {
                    "code": 409,
                    "error_code": "DUPLICATE_ENTRY",
                    "message": "数据已存在，不能重复创建",
                    "details": {"original_error": _sanitize_db_error(str(exc))},
                    "request_id": generate_request_id(),
                }
                status_code = 409
            else:
                response_data = {
                    "code": 400,
                    "error_code": "INTEGRITY_ERROR",
                    "message": "数据完整性约束冲突",
                    "details": {},
                    "request_id": generate_request_id(),
                }
                status_code = 400
        elif isinstance(exc, OperationalError):
            # 连接丢失、超时等
            response_data = {
                "code": 503,
                "error_code": "DATABASE_UNAVAILABLE",
                "message": "数据库暂时不可用，请稍后重试",
                "details": {},
                "request_id": generate_request_id(),
            }
            status_code = 503
        else:
            response_data = {
                "code": 500,
                "error_code": "DATABASE_ERROR",
                "message": "数据库操作失败",
                "details": {
                    "operation": "database_query",
                    "hint": "请联系管理员检查数据库状态"
                },
                "request_id": generate_request_id(),
            }
        
        # 数据库异常必须记录完整堆栈
        logger.error(
            f"数据库异常 | {error_info}\n"
            f"堆栈跟踪:\n{traceback.format_exc()}"
        )
        
    elif isinstance(exc, ValueError):
        # 值错误（类型转换失败等）
        status_code = 400
        response_data = {
            "code": status_code,
            "error_code": "INVALID_VALUE",
            "message": f"参数值无效: {str(exc)}",
            "details": {},
            "request_id": generate_request_id(),
        }
        logger.warning(f"值错误 | {error_info}")
        
    else:
        # 未预期的未知异常
        status_code = 500
        response_data = {
            "code": status_code,
            "error_code": "INTERNAL_SERVER_ERROR",
            "message": "服务器内部错误，请联系管理员",
            "details": {
                "error_id": generate_request_id(),
                "timestamp": datetime.now().isoformat()
            },
            "request_id": generate_request_id(),
        }
        
        # 未知异常必须记录完整堆栈
        logger.critical(
            f"⚠️  未捕获异常 | {error_info}\n"
            f"完整堆栈:\n{traceback.format_exc()}",
            exc_info=True
        )
    
    # 返回JSON响应
    return JSONResponse(
        status_code=status_code,
        content=response_data
    )


def generate_request_id() -> str:
    """
    生成唯一请求ID
    
    用于追踪和排查问题
    格式: REQ_时间戳_随机数
    """
    import uuid
    return f"REQ_{datetime.now().strftime('%Y%m%d%H%M%S')}_{uuid.uuid4().hex[:8]}"


def get_error_code_from_status(status_code: int) -> str:
    """根据HTTP状态码返回错误代码"""
    mapping = {
        400: "BAD_REQUEST",
        401: "UNAUTHORIZED",
        402: "PAYMENT_REQUIRED",
        403: "FORBIDDEN",
        404: "NOT_FOUND",
        405: "METHOD_NOT_ALLOWED",
        406: "NOT_ACCEPTABLE",
        407: "PROXY_AUTHENTICATION_REQUIRED",
        408: "REQUEST_TIMEOUT",
        409: "CONFLICT",
        410: "GONE",
        411: "LENGTH_REQUIRED",
        412: "PRECONDITION_FAILED",
        413: "PAYLOAD_TOO_LARGE",
        414: "URI_TOO_LONG",
        415: "UNSUPPORTED_MEDIA_TYPE",
        416: "RANGE_NOT_SATISFIABLE",
        417: "EXPECTATION_FAILED",
        418: "I_AM_A_TEAPOT",
        421: "MISDIRECTED_REQUEST",
        422: "UNPROCESSABLE_ENTITY",
        423: "LOCKED",
        424: "FAILED_DEPENDENCY",
        425: "TOO_EARLY",
        426: "UPGRADE_REQUIRED",
        428: "PRECONDITION_REQUIRED",
        429: "TOO_MANY_REQUESTS",
        431: "REQUEST_HEADER_FIELDS_TOO_LARGE",
        451: "UNAVAILABLE_FOR_LEGAL_REASONS",
        500: "INTERNAL_SERVER_ERROR",
        501: "NOT_IMPLEMENTED",
        502: "BAD_GATEWAY",
        503: "SERVICE_UNAVAILABLE",
        504: "GATEWAY_TIMEOUT",
        505: "HTTP_VERSION_NOT_SUPPORTED",
        506: "VARIANT_ALSO_NEGOTIATES",
        507: "INSUFFICIENT_STORAGE",
        508: "LOOP_DETECTED",
        510: "NOT_EXTENDED",
        511: "NETWORK_AUTHENTICATION_REQUIRED",
    }
    return mapping.get(status_code, f"HTTP_{status_code}")


def _sanitize_db_error(error_msg: str) -> str:
    """
    清洗数据库错误信息
    
    移除敏感信息（表名、字段名、SQL语句片段）
    只保留用户友好的错误描述
    """
    # 移除SQL语句片段
    sanitized = re.sub(r"'[^']*'", "'***'", error_msg)
    
    # 移除表名和列名（通常在反引号中）
    sanitized = re.sub(r'`[^`]+`', '`***`', sanitized)
    
    # 截断过长的错误信息
    if len(sanitized) > 200:
        sanitized = sanitized[:200] + "..."
    
    return sanitized


# 导出所有异常类和处理函数
__all__ = [
    'AppException',
    'BusinessException',
    'NotFoundException',
    'UnauthorizedException',
    'ForbiddenException',
    'ValidationException',
    'RateLimitException',
    'DatabaseException',
    'exception_handler',
    'generate_request_id',
]
