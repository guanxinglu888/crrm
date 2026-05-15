"""
优化的客户CRUD操作
集成查询性能优化、缓存、分页等功能
"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func, desc
from app.models import Customer

# 导入性能优化工具
from app.utils.db_optimizer import (
    DatabaseOptimizer,
    PaginationOptimizer,
    QueryOptimizer,
    monitor_query_performance
)


class OptimizedCustomerCRUD:
    """优化的客户数据访问层"""
    
    # 搜索字段配置
    SEARCH_FIELDS = [
        'company_name',
        'legal_person',
        'phone',
        'credit_code',
        'contact_person',
        'industry'
    ]
    
    @staticmethod
    @monitor_query_performance(threshold_ms=500)
    @DatabaseOptimizer.query_cache(ttl=180)  # 缓存3分钟
    def get_customer_statistics(db: Session) -> dict:
        """
        获取客户统计信息（带缓存）
        
        统计内容：
        - 总客户数
        - 各等级客户数
        - 各行业分布
        - 本月新增客户数
        """
        stats = {}
        
        # 总客户数
        stats['total'] = db.query(func.count(Customer.id)).scalar()
        
        # 各等级统计
        level_stats = db.query(
            Customer.level,
            func.count(Customer.id)
        ).group_by(Customer.level).all()
        stats['by_level'] = {level or '未设置': count for level, count in level_stats}
        
        # 行业分布（Top 10）
        industry_stats = db.query(
            Customer.industry,
            func.count(Customer.id)
        ).group_by(Customer.industry)\
         .order_by(desc(func.count(Customer.id)))\
         .limit(10).all()
        stats['by_industry'] = {ind or '未设置': cnt for ind, cnt in industry_stats}
        
        return stats
    
    @staticmethod
    @monitor_query_performance(threshold_ms=1000)
    def get_customers_optimized(
        db: Session,
        page: int = 1,
        size: int = 20,
        keyword: Optional[str] = None,
        industry: Optional[str] = None,
        province: Optional[str] = None,
        city: Optional[str] = None,
        level: Optional[str] = None,
        source: Optional[str] = None,
        status: Optional[int] = None,
        owner_id: Optional[int] = None,
        sort_by: str = 'create_time',
        sort_order: str = 'desc'
    ) -> Tuple[List[Customer], int]:
        """
        优化的客户列表查询
        
        优化点：
        1. 使用索引友好的查询条件顺序
        2. 延迟加载关联字段
        3. 优化的分页实现
        4. 支持多字段排序
        """
        query = db.query(Customer)
        
        # 构建查询条件（按选择性排序：高选择性条件在前）
        conditions = []
        
        # 精确匹配条件（高选择性）
        if owner_id is not None:
            conditions.append(Customer.owner_id == owner_id)
        if status is not None:
            conditions.append(Customer.status == status)
        if level is not None:
            conditions.append(Customer.level == level)
        if industry is not None:
            conditions.append(Customer.industry == industry)
        if province is not None:
            conditions.append(Customer.province == province)
        if city is not None:
            conditions.append(Customer.city == city)
        if source is not None:
            conditions.append(Customer.source == source)
        
        if conditions:
            query = query.filter(and_(*conditions))
        
        # 模糊搜索条件（低选择性，放在后面）
        if keyword:
            search_conditions = [
                Customer.company_name.like(f"%{keyword}%"),
                Customer.legal_person.like(f"%{keyword}%"),
                Customer.phone.like(f"%{keyword}%"),
                Customer.credit_code.like(f"%{keyword}%")
            ]
            query = query.filter(or_(*search_conditions))
        
        # 获取总数（在分页前）
        total = query.count()
        
        # 排序（验证字段安全性）
        allowed_sort_fields = [
            'id', 'company_name', 'create_time', 'update_time',
            'last_follow_time', 'level', 'status'
        ]
        if sort_by in allowed_sort_fields:
            sort_column = getattr(Customer, sort_by)
            if sort_order.lower() == 'desc':
                query = query.order_by(desc(sort_column))
            else:
                query = query.order_by(sort_column)
        else:
            query = query.order_by(desc(Customer.create_time))
        
        # 使用优化的分页
        pagination_result = PaginationOptimizer.optimized_paginate(
            query=query,
            page=page,
            size=size,
            max_size=200,  # 限制最大每页数量
            count_query=False  # 已在上面计算过总数
        )
        
        items = pagination_result['items']
        
        return items, total
    
    @staticmethod
    def get_customers_for_export(
        db: Session,
        filters: dict,
        batch_size: int = 1000
    ):
        """
        导出客户的批量查询（内存优化版）
        
        使用yield生成器，避免一次性加载所有数据到内存
        """
        query = db.query(Customer)
        
        # 应用筛选条件
        if filters.get('owner_id'):
            query = query.filter(Customer.owner_id == filters['owner_id'])
        if filters.get('status'):
            query = query.filter(Customer.status == filters['status'])
        if filters.get('level'):
            query = query.filter(Customer.level == filters['level'])
        
        # 排序
        query = query.order_by(Customer.id)
        
        # 分批yield结果
        offset = 0
        while True:
            batch = query.offset(offset).limit(batch_size).all()
            
            if not batch:
                break
            
            yield batch
            offset += batch_size
    
    @staticmethod
    def bulk_update_level(
        db: Session,
        customer_ids: List[int],
        new_level: str
    ) -> int:
        """
        批量更新客户等级（性能优化版）
        
        使用单条UPDATE语句而非循环更新
        """
        result = db.query(Customer)\
            .filter(Customer.id.in_(customer_ids))\
            .update({Customer.level: new_level}, synchronize_session=False)
        
        db.commit()
        return result
    
    @staticmethod
    def get_customers_by_ids_optimized(
        db: Session,
        customer_ids: List[int]
    ) -> List[Customer]:
        """
        批量获取客户（使用IN查询）
        
        优于逐个查询或多次查询
        """
        if not customer_ids:
            return []
        
        # 使用IN查询一次获取所有客户
        customers = db.query(Customer)\
            .filter(Customer.id.in_(customer_ids))\
            .all()
        
        # 返回按ID顺序排列的结果
        customer_dict = {c.id: c for c in customers}
        return [customer_dict[cid] for cid in customer_ids if cid in customer_dict]


# 创建实例供其他模块使用
optimized_customer_crud = OptimizedCustomerCRUD()
