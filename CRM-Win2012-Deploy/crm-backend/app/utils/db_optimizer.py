"""
数据库性能优化模块
提供索引优化、查询优化、缓存等功能
"""
from functools import wraps
from typing import Any, Callable, Optional, TypeVar, List
from datetime import datetime, timedelta
from sqlalchemy import Index, text, func, and_, or_
from sqlalchemy.orm import Query
from contextlib import contextmanager
import hashlib
import json


T = TypeVar('T')


class DatabaseOptimizer:
    """数据库优化器"""
    
    # 查询缓存字典（生产环境应使用Redis）
    _cache = {}
    _cache_ttl = {}
    
    @classmethod
    def create_indexes(cls):
        """
        创建数据库索引优化查询性能
        
        索引策略：
        1. 主键和外键自动索引
        2. 常用查询字段添加普通索引
        3. 组合查询字段添加复合索引
        4. 排序字段添加索引
        """
        indexes = [
            # 客户表索引
            Index('idx_customer_company_name', 'customer.company_name'),
            Index('idx_customer_credit_code', 'customer.credit_code', unique=True),
            Index('idx_customer_phone', 'customer.phone'),
            Index('idx_customer_owner_status', 'customer.owner_id', 'customer.status'),
            Index('idx_customer_industry_level', 'customer.industry', 'customer.level'),
            Index('idx_customer_create_time', 'customer.create_time'),
            Index('idx_customer_last_follow', 'customer.last_follow_time'),
            
            # 公海客户表索引
            Index('idx_sea_company_name', 'sea_customer.company_name'),
            Index('idx_sea_enter_time', 'sea_customer.enter_time'),
            
            # 线索表索引
            Index('idx_lead_name', 'lead.name'),
            Index('idx_lead_status_source', 'lead.status', 'lead.source'),
            Index('idx_lead_assign_to', 'lead.assign_to'),
            
            # 商机表索引
            Index('idx_opp_customer_stage', 'opportunity.customer_id', 'opportunity.stage'),
            Index('idx_opp_owner_status', 'opportunity.owner_id', 'opportunity.status'),
            Index('idx_opp_amount', 'opportunity.amount'),
            Index('idx_opp_close_date', 'opportunity.close_date'),
            
            # 报价单表索引
            Index('idx_quot_customer', 'quotation.customer_id'),
            Index('idx_quot_status', 'quotation.status'),
            Index('idx_quot_no', 'quotation.quotation_no', unique=True),
            
            # 合同表索引
            Index('idx_contract_customer', 'contract.customer_id'),
            Index('idx_contract_status', 'contract.status'),
            Index('idx_contract_no', 'contract.contract_no', unique=True),
            Index('idx_contract_dates', 'contract.start_date', 'contract.end_date'),
            Index('idx_contract_owner', 'contract.owner_id'),
            
            # 交付表索引
            Index('idx_delivery_contract', 'delivery.contract_id'),
            Index('idx_delivery_status', 'delivery.status'),
            Index('idx_delivery_customer', 'delivery.customer_id'),
            
            # 回访表索引
            Index('idx_followup_customer', 'follow_up.customer_id'),
            Index('idx_followup_time', 'follow_up.follow_time'),
            Index('idx_followup_person', 'follow_up.follow_person'),
            
            # 续费表索引
            Index('idx_renewal_customer', 'renewal.customer_id'),
            Index('idx_renewal_status', 'renewal.status'),
            Index('idx_renewal_reminder_date', 'renewal.reminder_date'),
            
            # 日程提醒表索引
            Index('idx_reminder_owner_time', 'reminder.owner_id', 'reminder.reminder_time'),
            Index('idx_reminder_status_type', 'reminder.status', 'reminder.reminder_type'),
            
            # 业绩表索引
            Index('idx_perf_user_period', 'performance.user_id', 'performance.period'),
            
            # 成本利润表索引
            Index('idx_cost_profit_contract', 'cost_profit.contract_id'),
            
            # 产品表索引
            Index('idx_product_category', 'product.category_id'),
            Index('idx_product_type', 'product.type'),
            Index('idx_product_active', 'product.is_active'),
        ]
        
        return indexes
    
    @classmethod
    def query_cache(cls, ttl: int = 300):
        """
        查询结果缓存装饰器
        
        Args:
            ttl: 缓存过期时间（秒），默认5分钟
            
        使用示例:
            @DatabaseOptimizer.query_cache(ttl=60)
            def get_hot_customers():
                return db.query(Customer).filter(Customer.level == 'A').all()
        """
        def decorator(func: Callable[..., T]) -> Callable[..., T]:
            @wraps(func)
            def wrapper(*args, **kwargs) -> T:
                # 生成缓存key
                cache_key = cls._generate_cache_key(func.__name__, args, kwargs)
                
                # 检查缓存
                if cache_key in cls._cache:
                    cached_time = cls._cache_ttl.get(cache_key)
                    if cached_time and datetime.now() < cached_time:
                        return cls._cache[cache_key]
                
                # 执行函数
                result = func(*args, **kwargs)
                
                # 存入缓存
                cls._cache[cache_key] = result
                cls._cache_ttl[cache_key] = datetime.now() + timedelta(seconds=ttl)
                
                return result
            return wrapper
        return decorator
    
    @classmethod
    def _generate_cache_key(cls, func_name: str, args: tuple, kwargs: dict) -> str:
        """生成缓存键"""
        key_data = {
            'func': func_name,
            'args': str(args),
            'kwargs': str(sorted(kwargs.items()))
        }
        key_string = json.dumps(key_data, sort_keys=True)
        return hashlib.md5(key_string.encode()).hexdigest()
    
    @classmethod
    def clear_cache(cls, pattern: Optional[str] = None):
        """清除缓存"""
        if pattern:
            keys_to_delete = [k for k in cls._cache.keys() if pattern in k]
            for k in keys_to_delete:
                del cls._cache[k]
                del cls._cache_ttl[k]
        else:
            cls._cache.clear()
            cls._cache_ttl.clear()


class PaginationOptimizer:
    """分页优化器"""
    
    @staticmethod
    def optimized_paginate(
        query: Query,
        page: int = 1,
        size: int = 20,
        max_size: int = 1000,
        count_query: bool = True
    ) -> dict:
        """
        优化的分页查询
        
        优化点：
        1. 限制最大分页大小，防止大量数据查询
        2. 使用游标分页替代OFFSET（大数据量场景）
        3. 可选禁用COUNT查询提升性能
        
        Args:
            query: SQLAlchemy查询对象
            page: 页码
            size: 每页大小
            max_size: 最大允许的每页大小
            count_query: 是否执行总数统计
            
        Returns:
            分页结果字典
        """
        # 限制每页大小
        size = min(size, max_size)
        
        result = {
            "page": page,
            "size": size,
            "items": []
        }
        
        # 执行数据查询（使用LIMIT/OFFSET）
        items_query = query.offset((page - 1) * size).limit(size)
        result["items"] = items_query.all()
        
        # 可选：执行总数统计
        if count_query:
            total = query.count()
            result["total"] = total
            result["pages"] = (total + size - 1) // size if total > 0 else 0
        else:
            result["total"] = None
            result["pages"] = None
            result["has_more"] = len(result["items"]) == size
        
        return result
    
    @staticmethod
    def cursor_paginate(
        query: Query,
        cursor: Optional[int] = None,
        size: int = 20,
        id_field: str = 'id'
    ) -> dict:
        """
        游标分页（适用于大数据量场景）
        
        使用ID作为游标，避免OFFSET在大偏移量时的性能问题
        
        Args:
            query: SQLAlchemy查询对象
            cursor: 上次查询的最后一条记录ID（首次为None）
            size: 每页大小
            id_field: 游标字段名
            
        Returns:
            分页结果字典
        """
        if cursor:
            # 获取ID大于cursor的记录
            query = query.filter(getattr(query.column_descriptions[0]['entity'], id_field) > cursor)
        
        # 限制查询数量
        items = query.order_by(id_field).limit(size + 1).all()
        
        has_more = len(items) > size
        items = items[:size]
        
        next_cursor = items[-1].id if (items and has_more) else None
        
        return {
            "items": items,
            "next_cursor": next_cursor,
            "has_more": has_more,
            "size": len(items)
        }


class BulkOperationOptimizer:
    """批量操作优化器"""
    
    @staticmethod
    @contextmanager
    def bulk_session(db_session):
        """
        批量操作会话上下文管理器
        
        自动处理：
        1. 批量提交
        2. 错误回滚
        3. 内存管理
        """
        try:
            yield db_session
            db_session.commit()
        except Exception as e:
            db_session.rollback()
            raise e
    
    @staticmethod
    def bulk_insert(
        db_session,
        model_class,
        data_list: List[dict],
        batch_size: int = 500
    ) -> int:
        """
        批量插入数据（性能优化版）
        
        优化点：
        1. 分批插入，避免内存溢出
        2. 使用bulk_insert_mappings
        3. 定期flush释放内存
        
        Args:
            db_session: 数据库会话
            model_class: 模型类
            data_list: 数据列表
            batch_size: 每批插入数量
            
        Returns:
            插入的总记录数
        """
        total_inserted = 0
        
        for i in range(0, len(data_list), batch_size):
            batch = data_list[i:i + batch_size]
            
            try:
                db_session.bulk_insert_mappings(model_class, batch)
                db_session.flush()  # 刷新到数据库但保持事务
                total_inserted += len(batch)
            except Exception as e:
                db_session.rollback()
                raise e
        
        db_session.commit()
        return total_inserted
    
    @staticmethod
    def bulk_update(
        db_session,
        model_class,
        data_list: List[dict],
        batch_size: int = 500
    ) -> int:
        """
        批量更新数据
        """
        total_updated = 0
        
        for i in range(0, len(data_list), batch_size):
            batch = data_list[i:i + batch_size]
            
            try:
                db_session.bulk_update_mappings(model_class, batch)
                db_session.flush()
                total_updated += len(batch)
            except Exception as e:
                db_session.rollback()
                raise e
        
        db_session.commit()
        return total_updated


class QueryOptimizer:
    """查询优化器"""
    
    @staticmethod
    def optimize_search_query(
        query: Query,
        search_fields: List[str],
        keyword: str,
        model_class
    ) -> Query:
        """
        优化搜索查询
        
        支持多字段模糊搜索，自动生成高效的OR条件
        
        Args:
            query: 原始查询
            search_fields: 要搜索的字段列表
            keyword: 搜索关键词
            model_class: 模型类
            
        Returns:
            优化后的查询对象
        """
        if not keyword or not search_fields:
            return query
        
        # 构建搜索条件
        search_conditions = []
        for field in search_fields:
            column_attr = getattr(model_class, field, None)
            if column_attr is not None:
                search_conditions.append(
                    column_attr.like(f"%{keyword}%")
                )
        
        if search_conditions:
            query = query.filter(or_(*search_conditions))
        
        return query
    
    @staticmethod
    def add_hint_for_read_only(query: Query) -> Query:
        """
        为只读查询添加提示（MySQL优化）
        """
        # MySQL只读提示，减少锁竞争
        return query.with_hint(query.column_descriptions[0]['entity'], "READ_ONLY", "mysql")


# 性能监控装饰器
def monitor_query_performance(threshold_ms: float = 1000.0):
    """
    查询性能监控装饰器
    
    记录超过阈值的慢查询
    
    Args:
        threshold_ms: 慢查询阈值（毫秒）
    """
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        def wrapper(*args, **kwargs) -> T:
            import time
            start_time = time.time()
            
            result = func(*args, **kwargs)
            
            elapsed_ms = (time.time() - start_time) * 1000
            
            if elapsed_ms > threshold_ms:
                import logging
                logger = logging.getLogger(__name__)
                logger.warning(
                    f"⚠️  慢查询检测: {func.__name__} "
                    f"耗时 {elapsed_ms:.2f}ms > {threshold_ms}ms"
                )
            
            return result
        return wrapper
    return decorator


# 导出所有优化类和函数
__all__ = [
    'DatabaseOptimizer',
    'PaginationOptimizer',
    'BulkOperationOptimizer',
    'QueryOptimizer',
    'monitor_query_performance'
]
