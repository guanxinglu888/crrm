"""
全局异常处理器增强版
提供统一的错误处理、友好错误信息、错误追踪、告警通知等功能
"""
import traceback
import logging
import sys
import re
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
    
    def __init__(self, message: str = "请求的资源不存在，请检查参数是否正确", resource: str = ""):
        super().__init__(
            message=message,
            code=404,
            error_code="NOT_FOUND",
            details={"resource": resource}
        )


class UnauthorizedException(AppException):
    """未授权异常"""
    
    def __init__(self, message: str = "未登录或登录状态已过期，请重新登录"):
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
    
    def __init__(self, message: str = "数据库操作失败，请稍后重试或联系管理员", operation: str = ""):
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
        field_messages = []

        # 字段中文映射
        field_name_map = {
            'customer_id': '客户',
            'opportunity_id': '关联商机',
            'sign_date': '签订日期',
            'start_date': '开始日期',
            'end_date': '结束日期',
            'amount': '合同金额',
            'payment_terms': '付款方式',
            'status': '合同状态',
            'responsible_person': '负责人',
            'contract_type': '合同类型',
            'content': '合同内容',
            'remarks': '备注',
            'page': '页码',
            'size': '每页数量',
            'id': 'ID',
        }

        # 错误类型中文映射
        error_type_map = {
            'int_parsing': '应为整数',
            'int_type': '应为整数',
            'float_parsing': '应为数字',
            'float_type': '应为数字',
            'missing': '必填项',
            'string_type': '应为文本',
            'string_too_short': '太短',
            'string_too_long': '太长',
            'value_error': '值错误',
            'date_from_datetime_parsing': '日期格式错误',
            'datetime_from_date_parsing': '日期格式错误',
            'enum': '选项无效',
            'literal_error': '选项无效',
            'url_parsing': 'URL格式错误',
            'uuid_parsing': 'UUID格式错误',
            'json_invalid': 'JSON格式错误',
            'list_type': '应为列表',
            'dict_type': '应为对象',
            'bool_parsing': '应为布尔值',
            'bool_type': '应为布尔值',
            'greater_than': '数值太小',
            'greater_than_equal': '数值太小',
            'less_than': '数值太大',
            'less_than_equal': '数值太大',
            'regex_error': '格式不符合要求',
        }

        for error in exc.errors():
            field_name = '.'.join(str(loc) for loc in error['loc'])
            # 提取最后一级字段名
            raw_field = str(error['loc'][-1]) if error['loc'] else field_name
            # 获取中文字段名
            cn_field = field_name_map.get(raw_field, raw_field)
            # 获取错误类型
            err_type = error.get('type', 'validation_error')
            # 获取中文错误描述
            err_msg = error_type_map.get(err_type, error['msg'])

            # 特殊处理：整数解析失败
            if err_type in ('int_parsing', 'int_type'):
                err_msg = f'{cn_field} 必须为整数，请检查输入内容'
            elif err_type in ('float_parsing', 'float_type'):
                err_msg = f'{cn_field} 必须为数字，请检查输入内容'
            elif err_type == 'missing':
                err_msg = f'{cn_field} 为必填项，不能为空'
            elif err_type in ('date_from_datetime_parsing', 'datetime_from_date_parsing'):
                err_msg = f'{cn_field} 日期格式不正确'
            elif err_type in ('greater_than', 'greater_than_equal', 'less_than', 'less_than_equal'):
                err_msg = f'{cn_field} {err_msg}'
            else:
                err_msg = f'{cn_field} {err_msg}'

            errors.append({
                "field": field_name,
                "message": err_msg,
                "type": err_type
            })
            field_messages.append(err_msg)

        # 构建友好的错误消息
        if len(field_messages) == 1:
            friendly_message = field_messages[0]
        elif len(field_messages) <= 3:
            friendly_message = '；'.join(field_messages)
        else:
            friendly_message = f'数据验证失败，共 {len(field_messages)} 处错误：' + '；'.join(field_messages[:3]) + f' 等'

        response_data = {
            "code": status_code,
            "error_code": "REQUEST_VALIDATION_ERROR",
            "message": friendly_message,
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
                    "message": "数据冲突：违反唯一性约束或外键关联，请检查数据是否存在重复",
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
            "message": f"参数值无效：{str(exc)}",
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
            "message": "服务器内部错误，请联系管理员并提供错误编号",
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
