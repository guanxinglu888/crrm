"""
性能监控中间件
记录API响应时间、数据库查询次数、慢查询检测
"""
import time
import logging
from functools import wraps
from typing import Callable
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response


# 配置日志
logger = logging.getLogger(__name__)


class PerformanceMonitorMiddleware(BaseHTTPMiddleware):
    """性能监控中间件"""
    
    # 慢请求阈值（毫秒）
    SLOW_REQUEST_THRESHOLD_MS = 2000
    
    # 慢查询阈值（毫秒）
    SLOW_QUERY_THRESHOLD_MS = 500
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        处理每个HTTP请求，记录性能指标
        """
        start_time = time.time()
        
        # 记录请求信息
        method = request.method
        url = request.url.path
        
        # 调用下一个中间件/路由处理函数
        response = await call_next(request)
        
        # 计算响应时间
        process_time_ms = (time.time() - start_time) * 1000
        
        # 记录性能指标
        self._log_performance(
            method=method,
            url=url,
            status_code=response.status_code,
            process_time_ms=process_time_ms
        )
        
        # 添加响应头（显示处理时间）
        response.headers["X-Process-Time"] = f"{process_time_ms:.2f}ms"
        
        return response
    
    def _log_performance(
        self,
        method: str,
        url: str,
        status_code: int,
        process_time_ms: float
    ):
        """记录性能指标"""
        
        # 判断是否为慢请求
        is_slow_request = process_time_ms > self.SLOW_REQUEST_THRESHOLD_MS
        
        if is_slow_request:
            logger.warning(
                f"🐌 慢请求检测 | "
                f"{method} {url} | "
                f"状态码: {status_code} | "
                f"耗时: {process_time_ms:.2f}ms (>{self.SLOW_REQUEST_THRESHOLD_MS}ms)"
            )
        else:
            logger.info(
                f"⚡ 请求完成 | "
                f"{method} {url} | "
                f"状态码: {status_code} | "
                f"耗时: {process_time_ms:.2f}ms"
            )


def track_query_performance(threshold_ms: float = 500.0):
    """
    数据库查询性能跟踪装饰器
    
    用于包装需要监控的数据库操作函数
    
    Args:
        threshold_ms: 慢查询阈值（毫秒）
    
    使用示例:
        @track_query_performance(threshold_ms=200)
        def get_complex_report(db):
            # 复杂的数据库查询
            pass
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            
            try:
                result = func(*args, **kwargs)
                
                elapsed_ms = (time.time() - start_time) * 1000
                
                if elapsed_ms > threshold_ms:
                    logger.warning(
                        f"🔍 慢SQL查询 | "
                        f"函数: {func.__name__} | "
                        f"耗时: {elapsed_ms:.2f}ms"
                    )
                
                return result
                
            except Exception as e:
                elapsed_ms = (time.time() - start_time) * 1000
                logger.error(
                    f"❌ 查询失败 | "
                    f"函数: {func.__name__} | "
                    f"错误: {str(e)} | "
                    f"耗时: {elapsed_ms:.2f}ms"
                )
                raise e
                
        return wrapper
    return decorator


class QueryCounter:
    """
    查询计数器
    用于统计每个请求中的数据库查询次数
    """
    
    _count = 0
    _queries = []
    
    @classmethod
    def reset(cls):
        """重置计数器"""
        cls._count = 0
        cls._queries = []
    
    @classmethod
    def increment(cls, query: str = ""):
        """增加计数"""
        cls._count += 1
        cls._queries.append({
            'query': query[:100],  # 只保留前100字符
            'time': time.time()
        })
    
    @classmethod
    def get_count(cls) -> int:
        """获取当前查询次数"""
        return cls._count
    
    @classmethod
    def get_summary(cls) -> dict:
        """获取查询统计摘要"""
        return {
            'total_queries': cls._count,
            'queries': cls._queries[-10:]  # 最后10条查询
        }


def monitor_database_queries():
    """
    数据库查询监控上下文管理器
    
    使用示例:
        with monitor_database_queries():
            # 执行一些数据库操作
            customers = db.query(Customer).all()
            
        summary = QueryCounter.get_summary()
        print(f"执行了{summary['total_queries']}次查询")
    """
    class DatabaseQueryMonitor:
        def __enter__(self):
            QueryCounter.reset()
            return self
        
        def __exit__(self, exc_type, exc_val, exc_tb):
            summary = QueryCounter.get_summary()
            
            if summary['total_queries'] > 20:  # 单个操作超过20次查询可能存在N+1问题
                logger.warning(
                    f"⚠️  N+1查询警告 | "
                    f"总查询次数: {summary['total_queries']} | "
                    f"建议优化批量查询"
                )
            
            return False
    
    return DatabaseQueryMonitor()


# 性能统计收集器
class PerformanceStatsCollector:
    """性能统计数据收集器"""
    
    _stats = {
        'requests': [],
        'slow_requests': [],
        'slow_queries': [],
    }
    
    @classmethod
    def record_request(cls, data: dict):
        """记录请求数据"""
        cls._stats['requests'].append(data)
        
        if data.get('is_slow'):
            cls._stats['slow_requests'].append(data)
    
    @classmethod
    def record_slow_query(cls, data: dict):
        """记录慢查询"""
        cls._stats['slow_queries'].append(data)
    
    @classmethod
    def get_stats(cls) -> dict:
        """获取性能统计"""
        return {
            'total_requests': len(cls._stats['requests']),
            'slow_requests_count': len(cls._stats['slow_requests']),
            'slow_queries_count': len(cls._stats['slow_queries']),
            'avg_response_time': (
                sum(r['response_time'] for r in cls._stats['requests']) /
                len(cls._stats['requests'])
                if cls._stats['requests'] else 0
            ),
            'recent_slow_requests': cls._stats['slow_requests'][-5:],
            'recent_slow_queries': cls._stats['slow_queries'][-5:]
        }
    
    @classmethod
    def clear_stats(cls):
        """清除统计数据"""
        cls._stats = {
            'requests': [],
            'slow_requests': [],
            'slow_queries': []
        }


# 导出所有组件
__all__ = [
    'PerformanceMonitorMiddleware',
    'track_query_performance',
    'QueryCounter',
    'monitor_database_queries',
    'PerformanceStatsCollector'
]
