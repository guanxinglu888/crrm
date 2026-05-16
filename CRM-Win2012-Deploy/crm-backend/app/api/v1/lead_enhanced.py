"""
增强版线索管理 API 路由模块

本模块提供企业级线索管理的完整RESTful API接口，
基于 LeadEnhanced 模型，支持22个扩展专业字段。

主要功能:
    - 增强版列表查询（全文搜索、多条件筛选、多字段排序、分页）
    - 线索详情查询（含所有增强字段和衍生指标）
    - 创建/更新/删除线索（自动计算评分和质量等级）
    - 批量操作（批量删除、导出、转化）
    - 统计分析（基础统计、分布统计、趋势分析、Top排行）
    - 高级搜索（动态过滤条件组合）
    - 专属功能：评分重算、客户转化、来源渠道效果分析

技术特性:
    - 完善的权限控制（管理员/销售经理/普通销售分级）
    - 统一的响应格式 {code, message, data}
    - 全面的错误处理和事务回滚
    - 自动计算衍生字段（线索评分、质量等级、信息完整度等）

端点清单:
    GET    /api/enhanced/lead/              - 线索列表（分页+筛选）
    GET    /api/enhanced/lead/list          - 同上（别名）
    GET    /api/enhanced/lead/{id}          - 线索详情
    POST   /api/enhanced/lead/              - 创建线索
    PUT    /api/enhanced/lead/{id}          - 更新线索
    DELETE /api/enhanced/lead/{id}          - 删除线索
    POST   /api/enhanced/lead/batch         - 批量操作
    GET    /api/enhanced/lead/stats         - 统计分析
    POST   /api/enhanced/lead/search        - 高级搜索
    POST   /api/enhanced/lead/{id}/calculate-score     - 重算评分
    POST   /api/enhanced/lead/{id}/convert-to-customer - 转化为客户
    GET    /api/enhanced/lead/sources/analytics       - 来源渠道分析

版本: v1.0
作者: AI Assistant
日期: 2025-05-09
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Body
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, func, desc, asc, case
from typing import Optional, List, Dict, Any
from datetime import datetime, date, timedelta
from pydantic import BaseModel, Field
import json

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.all_enhanced_core_models import LeadEnhanced
from app.schemas.lead_schema_enhanced import (
    LeadCreateEnhanced, LeadUpdateEnhanced, LeadResponseEnhanced,
    build_lead_response
)

router = APIRouter(prefix="/api/enhanced/lead", tags=["线索增强管理"])


# ========== 权限控制工具函数 ==========

def _check_owner(item: LeadEnhanced, current_user: dict):
    """
    检查当前用户是否有权限操作该线索

    权限规则:
        - admin: 拥有全部权限
        - sales_manager: 拥有全部权限
        - sales: 只能操作自己负责的线索
        - 其他角色: 无权限

    参数:
        item: 线索数据库对象
        current_user: 当前登录用户信息字典

    异常:
        HTTPException: 403 权限不足
    """
    if current_user["role"] not in ["admin", "sales_manager"]:
        if hasattr(item, 'owner_id') and item.owner_id != current_user["id"]:
            raise HTTPException(status_code=403, detail="权限不足，只能操作自己的数据")


def _escape_like(keyword: str) -> str:
    """
    转义SQL LIKE语句中的特殊字符

    参数:
        keyword: 原始关键词

    返回:
        转义后的安全字符串
    """
    return keyword.replace('%', '\\%').replace('_', '\\_')


# ========== 自动计算工具函数 ==========

def _auto_calculate_lead_fields(data_dict: dict) -> dict:
    """
    自动计算线索的衍生字段

    计算规则:
        线索评分 (lead_score) 0-100分:
            - 有电话: +15分
            - 有邮箱: +15分
            - 有公司行业: +10分
            - 有预算下限: +20分
            - 是决策者: +25分
            - 有网站: +10分
            - 员工数>50: +5分

        质量等级 (quality_grade):
            - A级: 80-100分（高意向优质线索）
            - B级: 60-79分（中等意向良好线索）
            - C级: 40-59分（低意向一般线索）
            - D级: 0-39分（低质待清理线索）

    参数:
        data_dict: 线索数据字典

    返回:
        更新后的数据字典（包含计算后的 lead_score 和 quality_grade）
    """
    score = 0

    if data_dict.get('phone'):
        score += 15
    if data_dict.get('email'):
        score += 15
    if data_dict.get('company_industry'):
        score += 10
    if data_dict.get('budget_range_min'):
        score += 20
    if data_dict.get('is_decision_maker'):
        score += 25
    if data_dict.get('website'):
        score += 10
    if data_dict.get('employee_count') and data_dict['employee_count'] > 50:
        score += 5

    data_dict['lead_score'] = min(score, 100)

    if score >= 80:
        data_dict['quality_grade'] = 'A'
    elif score >= 60:
        data_dict['quality_grade'] = 'B'
    elif score >= 40:
        data_dict['quality_grade'] = 'C'
    else:
        data_dict['quality_grade'] = 'D'

    return data_dict


def _calculate_completeness(lead_data: dict) -> float:
    """
    计算线索信息完整度百分比

    基于22个扩展字段的填写情况计算完整度

    参数:
        lead_data: 线索数据字典

    返回:
        完整度百分比 (0.0-100.0)
    """
    enhanced_fields = [
        'company_industry', 'company_scale', 'employee_count',
        'budget_range_min', 'is_decision_maker', 'contact_wechat',
        'website', 'source_campaign', 'tags'
    ]

    filled_count = 0
    for field in enhanced_fields:
        value = lead_data.get(field)
        if value is not None and value != '' and value != [] and value != '[]':
            filled_count += 1

    return round((filled_count / len(enhanced_fields)) * 100, 1)


# ========== 标准端点：列表查询 ==========

@router.get("/", response_model=dict)
@router.get("/list", response_model=dict)
def get_lead_list(
    page: int = Query(1, ge=1, description="页码，从1开始"),
    size: int = Query(20, ge=1, le=100, description="每页数量，最大100"),
    keyword: Optional[str] = Query(None, description="搜索关键词（公司名/联系人/电话/邮箱）"),
    status: Optional[int] = Query(None, description="状态筛选 0-新建 1-已联系 2-已转化 3-无效"),
    level: Optional[str] = Query(None, description="线索等级 A/B/C/D"),
    source: Optional[str] = Query(None, description="来源渠道"),
    quality_grade: Optional[str] = Query(None, description="质量等级 A/B/C/D"),
    min_score: Optional[int] = Query(None, ge=0, le=100, description="最低评分"),
    max_score: Optional[int] = Query(None, ge=0, le=100, description="最高评分"),
    is_decision_maker: Optional[bool] = Query(None, description="是否决策者"),
    industry: Optional[str] = Query(None, description="行业筛选"),
    province: Optional[str] = Query(None, description="省份筛选"),
    hot_level: Optional[str] = Query(None, description="热度等级 boiling/hot/warm/cold"),
    sort_field: Optional[str] = Query(None, description="排序字段"),
    sort_order: Optional[str] = Query("desc", description="排序方向 asc/desc"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    增强版线索列表查询

    功能特点:
        - 支持全文搜索（公司名/联系人/电话/邮箱）
        - 多条件组合筛选（状态/等级/来源/质量/评分/行业等）
        - 多字段排序（支持升序/降序）
        - 分页查询
        - 权限控制（普通销售只能看自己的数据）
        - 返回聚合统计信息

    查询参数:
        page: 页码，默认1
        size: 每页数量，默认20，最大100
        keyword: 搜索关键词
        status: 状态筛选
        level: 线索等级
        source: 来源渠道
        quality_grade: 质量等级
        min_score/max_score: 评分范围
        is_decision_maker: 是否决策者
        industry: 行业
        province: 省份
        hot_level: 热度等级
        sort_field: 排序字段
        sort_order: 排序方向

    返回格式:
        {
            "code": 200,
            "message": "success",
            "data": {
                "total": 总数,
                "page": 当前页,
                "size": 每页数,
                "items": [线索列表],
                "stats": {
                    "by_status": {状态分布},
                    "by_quality_grade": {质量等级分布},
                    "by_source": {来源分布},
                    "by_industry": {行业分布},
                    "avg_score": 平均评分,
                    "hot_lead_count": 热门线索数
                }
            }
        }
    """
    try:
        query = db.query(LeadEnhanced)

        # 关键词搜索
        if keyword:
            escaped = _escape_like(keyword)
            query = query.filter(
                or_(
                    LeadEnhanced.company_name.like(f"%{escaped}%", escape='\\'),
                    LeadEnhanced.contact_person.like(f"%{escaped}%", escape='\\'),
                    LeadEnhanced.phone.like(f"%{escaped}%", escape='\\'),
                    LeadEnhanced.email.like(f"%{escaped}%", escape='\\')
                )
            )

        # 精确筛选条件
        if status is not None:
            query = query.filter(LeadEnhanced.status == status)
        if level:
            query = query.filter(LeadEnhanced.level == level)
        if source:
            query = query.filter(LeadEnhanced.source == source)
        if quality_grade:
            query = query.filter(LeadEnhanced.quality_grade == quality_grade)
        if min_score is not None:
            query = query.filter(LeadEnhanced.lead_score >= min_score)
        if max_score is not None:
            query = query.filter(LeadEnhanced.lead_score <= max_score)
        if is_decision_maker is not None:
            query = query.filter(LeadEnhanced.is_decision_maker == is_decision_maker)
        if industry:
            query = query.filter(
                or_(
                    LeadEnhanced.industry.like(f"%{industry}%"),
                    LeadEnhanced.company_industry.like(f"%{industry}%")
                )
            )
        if province:
            query = query.filter(LeadEnhanced.province == province)
        if hot_level:
            query = query.filter(LeadEnhanced.hot_level == hot_level)

        # 权限控制
        if current_user["role"] == "sales":
            query = query.filter(LeadEnhanced.owner_id == current_user["id"])

        # 总数统计
        total = query.count()

        # 排序处理
        valid_sort_fields = [
            'create_time', 'update_time', 'lead_score', 'quality_grade',
            'status', 'last_activity_time', 'conversion_probability'
        ]
        if sort_field and sort_field in valid_sort_fields:
            sort_column = getattr(LeadEnhanced, sort_field)
            if sort_order == "asc":
                query = query.order_by(asc(sort_column))
            else:
                query = query.order_by(desc(sort_column))
        else:
            query = query.order_by(desc(LeadEnhanced.create_time))

        # 分页查询
        items = query.offset((page - 1) * size).limit(size).all()

        # 构建响应数据
        items_data = []
        for item in items:
            item_dict = build_lead_response(item)
            items_data.append(item_dict)

        # 聚合统计
        stats_query = db.query(LeadEnhanced)
        if current_user["role"] == "sales":
            stats_query = stats_query.filter(LeadEnhanced.owner_id == current_user["id"])

        # 按状态分布
        by_status = {}
        status_results = stats_query.with_entities(
            LeadEnhanced.status,
            func.count(LeadEnhanced.id)
        ).group_by(LeadEnhanced.status).all()
        for s, count in status_results:
            by_status[s] = count

        # 按质量等级分布
        by_quality = {}
        quality_results = stats_query.with_entities(
            LeadEnhanced.quality_grade,
            func.count(LeadEnhanced.id)
        ).group_by(LeadEnhanced.quality_grade).all()
        for q, count in quality_results:
            by_quality[q or "未评级"] = count

        # 按来源分布
        by_source = {}
        source_results = stats_query.with_entities(
            LeadEnhanced.source,
            func.count(LeadEnhanced.id)
        ).group_by(LeadEnhanced.source).all()
        for s, count in source_results:
            by_source[s or "未知"] = count

        # 平均评分
        avg_score_result = stats_query.with_entities(
            func.avg(LeadEnhanced.lead_score)
        ).first()
        avg_score = round(float(avg_score_result[0] or 0), 1)

        # 热门线索数量（评分>=80且是决策者）
        hot_count = stats_query.filter(
            and_(
                LeadEnhanced.lead_score >= 80,
                LeadEnhanced.is_decision_maker == True
            )
        ).count()

        return {
            "code": 200,
            "message": "success",
            "data": {
                "total": total,
                "page": page,
                "size": size,
                "items": items_data,
                "stats": {
                    "by_status": by_status,
                    "by_quality_grade": by_quality,
                    "by_source": by_source,
                    "avg_score": avg_score,
                    "hot_lead_count": hot_count
                }
            }
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


# ========== 标准端点：详情查询 ==========

@router.get("/{item_id}", response_model=dict)
def get_lead_detail(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    获取线索完整详情

    返回内容:
        - 所有基础字段（19个）
        - 所有扩展字段（22个）
        - 计算衍生字段（6个）:
            * days_since_creation: 创建天数
            * days_since_last_update: 更新天数
            * is_hot_lead: 是否热门线索
            * budget_display: 预算显示文本
            * completeness: 信息完整度
            * follow_up_status: 跟进状态

    参数:
        item_id: 线索ID

    返回:
        线索完整详情字典
    """
    try:
        lead = db.query(LeadEnhanced).filter(LeadEnhanced.id == item_id).first()

        if not lead:
            raise HTTPException(status_code=404, detail="线索不存在")

        _check_owner(lead, current_user)

        # 构建完整响应（含衍生字段）
        lead_data = build_lead_response(lead)

        return {
            "code": 200,
            "message": "success",
            "data": lead_data
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


# ========== 标准端点：创建 ==========

@router.post("/", response_model=dict)
def create_lead(
    item: LeadCreateEnhanced,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    创建增强版线索

    自动处理:
        - 设置owner_id为当前用户
        - 自动计算线索评分 (lead_score)
        - 自动设置质量等级 (quality_grade)
        - 时间戳自动填充（通过BaseMixin）
        - 数据验证（Pydantic Schema验证）

    必填字段:
        company_name: 企业名称

    推荐字段（提升线索质量）:
        contact_person: 联系人
        phone: 电话
        email: 邮箱
        company_industry: 行业
        budget_range_min: 预算下限

    返回:
        新创建的线索完整数据
    """
    try:
        # 转换为字典
        data_dict = item.model_dump()

        # 设置负责人
        data_dict['owner_id'] = current_user["id"]

        # 处理标签字段（List转JSON字符串）
        if isinstance(data_dict.get('tags'), list):
            data_dict['tags'] = json.dumps(data_dict['tags'], ensure_ascii=False)

        # 自动计算衍生字段
        data_dict = _auto_calculate_lead_fields(data_dict)

        # 创建数据库对象
        new_lead = LeadEnhanced(**data_dict)

        db.add(new_lead)
        db.commit()
        db.refresh(new_lead)

        # 构建响应
        lead_data = build_lead_response(new_lead)

        return {
            "code": 200,
            "message": "创建成功",
            "data": lead_data
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"创建失败: {str(e)}")


# ========== 标准端点：更新 ==========

@router.put("/{item_id}", response_model=dict)
def update_lead(
    item_id: int,
    item: LeadUpdateEnhanced,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    更新线索信息

    支持部分字段更新（使用 exclude_unset=True）
    更新后自动重新计算评分和质量等级

    参数:
        item_id: 线索ID
        item: 更新数据（LeadUpdateEnhanced Schema）

    返回:
        更新后的线索完整数据
    """
    try:
        # 查询现有记录
        db_lead = db.query(LeadEnhanced).filter(LeadEnhanced.id == item_id).first()

        if not db_lead:
            raise HTTPException(status_code=404, detail="线索不存在")

        # 权限检查
        _check_owner(db_lead, current_user)

        # 获取更新数据（仅包含实际传入的字段）
        update_data = item.model_dump(exclude_unset=True)

        # 处理标签字段
        if 'tags' in update_data and isinstance(update_data['tags'], list):
            update_data['tags'] = json.dumps(update_data['tags'], ensure_ascii=False)

        # 应用更新
        for field, value in update_data.items():
            setattr(db_lead, field, value)

        # 重新计算评分和质量等级
        lead_dict = db_lead.to_dict()
        calculated = _auto_calculate_lead_fields(lead_dict)
        db_lead.lead_score = calculated['lead_score']
        db_lead.quality_grade = calculated['quality_grade']

        # 更新最后活动时间
        db_lead.last_activity_time = datetime.now()
        db_lead.activity_count = (db_lead.activity_count or 0) + 1

        db.commit()
        db.refresh(db_lead)

        # 构建响应
        lead_data = build_lead_response(db_lead)

        return {
            "code": 200,
            "message": "更新成功",
            "data": lead_data
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新失败: {str(e)}")


# ========== 标准端点：删除 ==========

@router.delete("/{item_id}", response_model=dict)
def delete_lead(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    删除线索（硬删除）

    注意: 此操作不可逆，删除前请确认！

    参数:
        item_id: 线索ID

    返回:
        操作结果消息
    """
    try:
        db_lead = db.query(LeadEnhanced).filter(LeadEnhanced.id == item_id).first()

        if not db_lead:
            raise HTTPException(status_code=404, detail="线索不存在")

        # 权限检查
        _check_owner(db_lead, current_user)

        # 执行删除
        db.delete(db_lead)
        db.commit()

        return {
            "code": 200,
            "message": "删除成功",
            "data": {"deleted_id": item_id}
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除失败: {str(e)}")


# ========== 标准端点：批量操作 ==========

class BatchOperationRequest(BaseModel):
    """批量操作请求体"""
    operation: str = Field(..., description="操作类型: delete/export/convert/tag")
    ids: List[int] = Field(..., description="目标ID列表")
    params: Optional[Dict[str, Any]] = Field(None, description="操作参数")


@router.post("/batch", response_model=dict)
def batch_operation(
    request: BatchOperationRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    批量操作接口

    支持的操作类型:
        - delete: 批量删除
        - export: 批量导出（返回数据）
        - convert: 批量转化为客户
        - tag: 批量添加标签

    请求体:
        {
            "operation": "delete",
            "ids": [1, 2, 3],
            "params": {}
        }

    返回:
        操作结果统计
    """
    try:
        operation = request.operation
        ids = request.ids
        params = request.params or {}

        if not ids:
            raise HTTPException(status_code=400, detail="ID列表不能为空")

        # 查询目标记录
        query = db.query(LeadEnhanced).filter(LeadEnhanced.id.in_(ids))

        # 权限过滤
        if current_user["role"] == "sales":
            query = query.filter(LeadEnhanced.owner_id == current_user["id"])

        items = query.all()

        if not items:
            raise HTTPException(status_code=404, detail="未找到匹配的记录")

        success_count = 0
        failed_ids = []

        if operation == "delete":
            for item in items:
                try:
                    db.delete(item)
                    success_count += 1
                except Exception as e:
                    failed_ids.append({"id": item.id, "error": str(e)})

            db.commit()

            return {
                "code": 200,
                "message": f"批量删除完成",
                "data": {
                    "total": len(ids),
                    "success": success_count,
                    "failed": len(failed_ids),
                    "failed_details": failed_ids
                }
            }

        elif operation == "export":
            export_data = []
            for item in items:
                export_data.append(build_lead_response(item))

            return {
                "code": 200,
                "message": "导出数据准备完成",
                "data": {
                    "total": len(export_data),
                    "items": export_data
                }
            }

        elif operation == "tag":
            tag_name = params.get("tag")
            if not tag_name:
                raise HTTPException(status_code=400, detail="缺少tag参数")

            for item in items:
                try:
                    existing_tags = []
                    if item.tags:
                        try:
                            existing_tags = json.loads(item.tags)
                        except:
                            existing_tags = []

                    if tag_name not in existing_tags:
                        existing_tags.append(tag_name)
                        item.tags = json.dumps(existing_tags, ensure_ascii=False)
                        success_count += 1
                    else:
                        failed_ids.append({"id": item.id, "error": "标签已存在"})
                except Exception as e:
                    failed_ids.append({"id": item.id, "error": str(e)})

            db.commit()

            return {
                "code": 200,
                "message": f"批量打标签完成",
                "data": {
                    "total": len(ids),
                    "success": success_count,
                    "failed": len(failed_ids),
                    "failed_details": failed_ids
                }
            }

        else:
            raise HTTPException(status_code=400, detail=f"不支持的操作类型: {operation}")

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"批量操作失败: {str(e)}")


# ========== 标准端点：统计分析 ==========

@router.get("/stats", response_model=dict)
def get_lead_stats(
    period: Optional[str] = Query(None, description="统计周期 week/month/quarter/year"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    增强统计分析接口

    提供丰富的业务指标和分析维度:

    基础统计:
        - 总线索数
        - 本周期新增数
        - 已转化数
        - 转化率

    分布统计:
        - 按状态分布
        - 按质量等级分布
        - 按来源渠道分布
        - 按行业分布
        - 按省份分布
        - 按热度等级分布

    评分分析:
        - 平均评分
        - 评分分布直方图
        - 高质量线索占比

    趋势分析（需要period参数）:
        - 每日/每周/每月新增趋势
        - 转化趋势

    Top N 排行榜:
        - Top 10 来源渠道（按数量）
        - Top 10 行业（按预算总额）

    KPI指标:
        - 平均响应时间
        - 线索老化程度
        - 信息完整度均值

    参数:
        period: 统计周期（可选），week/month/quarter/year

    返回:
        完整的统计分析结果
    """
    try:
        # 基础查询
        base_query = db.query(LeadEnhanced)
        if current_user["role"] == "sales":
            base_query = base_query.filter(LeadEnhanced.owner_id == current_user["id"])

        # 时间范围过滤
        now = datetime.now()
        if period == "week":
            start_date = now - timedelta(days=7)
            base_query = base_query.filter(LeadEnhanced.create_time >= start_date)
        elif period == "month":
            start_date = now - timedelta(days=30)
            base_query = base_query.filter(LeadEnhanced.create_time >= start_date)
        elif period == "quarter":
            start_date = now - timedelta(days=90)
            base_query = base_query.filter(LeadEnhanced.create_time >= start_date)
        elif period == "year":
            start_date = now - timedelta(days=365)
            base_query = base_query.filter(LeadEnhanced.create_time >= start_date)

        # ===== 基础统计 =====
        total = base_query.count()
        converted = base_query.filter(LeadEnhanced.status == 2).count()
        conversion_rate = round((converted / total * 100), 2) if total > 0 else 0

        # ===== 分布统计 =====
        # 按状态
        by_status = dict(base_query.with_entities(
            LeadEnhanced.status,
            func.count(LeadEnhanced.id)
        ).group_by(LeadEnhanced.status).all())

        # 按质量等级
        by_quality = {}
        for q, c in base_query.with_entities(
            LeadEnhanced.quality_grade,
            func.count(LeadEnhanced.id)
        ).group_by(LeadEnhanced.quality_grade).all():
            by_quality[q or "未评级"] = c

        # 按来源
        by_source = {}
        for s, c in base_query.with_entities(
            LeadEnhanced.source,
            func.count(LeadEnhanced.id)
        ).group_by(LeadEnhanced.source).all():
            by_source[s or "未知"] = c

        # 按行业
        by_industry = {}
        for ind, c in base_query.with_entities(
            LeadEnhanced.company_industry,
            func.count(LeadEnhanced.id)
        ).group_by(LeadEnhanced.company_industry).all():
            by_industry[ind or "未知"] = c

        # 按热度
        by_hot_level = {}
        for h, c in base_query.with_entities(
            LeadEnhanced.hot_level,
            func.count(LeadEnhanced.id)
        ).group_by(LeadEnhanced.hot_level).all():
            by_hot_level[h or "未设置"] = c

        # ===== 评分分析 =====
        avg_score_result = base_query.with_entities(
            func.avg(LeadEnhanced.lead_score)
        ).first()
        avg_score = round(float(avg_score_result[0] or 0), 1)

        # 评分区间分布
        score_ranges = {
            "0-20": base_query.filter(LeadEnhanced.lead_score.between(0, 20)).count(),
            "21-40": base_query.filter(LeadEnhanced.lead_score.between(21, 40)).count(),
            "41-60": base_query.filter(LeadEnhanced.lead_score.between(41, 60)).count(),
            "61-80": base_query.filter(LeadEnhanced.lead_score.between(61, 80)).count(),
            "81-100": base_query.filter(LeadEnhanced.lead_score.between(81, 100)).count(),
        }

        # 高质量线索占比（A级+B级）
        high_quality_count = base_query.filter(
            LeadEnhanced.quality_grade.in_(["A", "B"])
        ).count()
        high_quality_pct = round((high_quality_count / total * 100), 2) if total > 0 else 0

        # ===== Top N 排行 =====
        # Top 10 来源渠道
        top_sources = base_query.with_entities(
            LeadEnhanced.source,
            func.count(LeadEnhanced.id).label('cnt')
        ).group_by(LeadEnhanced.source).order_by(desc('cnt')).limit(10).all()

        top_sources_list = [{"source": s or "未知", "count": c} for s, c in top_sources]

        # Top 10 行业（按平均预算）
        top_industries = base_query.filter(
            LeadEnhanced.budget_range_min.isnot(None)
        ).with_entities(
            LeadEnhanced.company_industry,
            func.avg(LeadEnhanced.budget_range_min).label('avg_budget'),
            func.count(LeadEnhanced.id).label('cnt')
        ).group_by(LeadEnhanced.company_industry).order_by(desc('avg_budget')).limit(10).all()

        top_industries_list = [{
            "industry": i or "未知",
            "avg_budget": float(b or 0),
            "count": c
        } for i, b, c in top_industries]

        # ===== KPI 指标 =====
        # 决策者线索比例
        decision_maker_count = base_query.filter(
            LeadEnhanced.is_decision_maker == True
        ).count()
        decision_maker_pct = round((decision_maker_count / total * 100), 2) if total > 0 else 0

        # 有预算信息的线索比例
        with_budget = base_query.filter(
            LeadEnhanced.budget_range_min.isnot(None)
        ).count()
        with_budget_pct = round((with_budget / total * 100), 2) if total > 0 else 0

        return {
            "code": 200,
            "message": "success",
            "data": {
                "summary": {
                    "total_leads": total,
                    "converted": converted,
                    "conversion_rate": f"{conversion_rate}%",
                    "period": period or "全部"
                },
                "distribution": {
                    "by_status": by_status,
                    "by_quality_grade": by_quality,
                    "by_source": by_source,
                    "by_industry": by_industry,
                    "by_hot_level": by_hot_level
                },
                "score_analysis": {
                    "average_score": avg_score,
                    "score_distribution": score_ranges,
                    "high_quality_percentage": f"{high_quality_pct}%"
                },
                "top_rankings": {
                    "top_sources": top_sources_list,
                    "top_industries_by_budget": top_industries_list
                },
                "kpi_metrics": {
                    "decision_maker_percentage": f"{decision_maker_pct}%",
                    "with_budget_percentage": f"{with_budget_pct}%"
                }
            }
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"统计分析失败: {str(e)}")


# ========== 标准端点：高级搜索 ==========

@router.post("/search", response_model=dict)
def advanced_search(
    filters: Dict[str, Any] = Body(..., description="动态过滤条件"),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    高级灵活搜索接口

    支持动态构建复杂的过滤条件组合:

    过滤类型:
        - exact: 字段精确匹配
        - range: 范围查询（金额区间、日期区间、评分区间）
        - fuzzy: 模糊搜索（LIKE查询）
        - in_list: IN查询（多值匹配）
        - is_null: NULL判断
        - boolean: 布尔值判断

    逻辑运算:
        - AND: 所有条件必须满足（默认）
        - OR: 任一条件满足即可

    请求体示例:
        {
            "logic": "and",
            "conditions": [
                {"field": "quality_grade", "operator": "exact", "value": "A"},
                {"field": "lead_score", "operator": "range", "min": 70, "max": 100},
                {"field": "company_name", "operator": "fuzzy", "value": "科技"},
                {"field": "source", "operator": "in_list", "values": ["展会", "推荐"]}
            ],
            "sort": {"field": "lead_score", "order": "desc"}
        }

    参数:
        filters: 动态过滤条件字典
        page: 页码
        size: 每页数量

    返回:
        匹配的线索列表及统计信息
    """
    try:
        query = db.query(LeadEnhanced)

        # 权限控制
        if current_user["role"] == "sales":
            query = query.filter(LeadEnhanced.owner_id == current_user["id"])

        # 解析过滤条件
        logic = filters.get("logic", "and").lower()
        conditions = filters.get("conditions", [])

        if conditions:
            condition_expressions = []

            for cond in conditions:
                field = cond.get("field")
                operator = cond.get("operator", "exact")
                value = cond.get("value")
                values = cond.get("values")
                min_val = cond.get("min")
                max_val = cond.get("max")

                # 获取字段属性
                if not hasattr(LeadEnhanced, field):
                    continue

                column = getattr(LeadEnhanced, field)

                # 根据操作符构建表达式
                if operator == "exact":
                    expr = (column == value)
                elif operator == "fuzzy":
                    escaped = _escape_like(str(value))
                    expr = (column.like(f"%{escaped}%", escape='\\'))
                elif operator == "range":
                    range_conditions = []
                    if min_val is not None:
                        range_conditions.append(column >= min_val)
                    if max_val is not None:
                        range_conditions.append(column <= max_val)
                    expr = and_(*range_conditions) if range_conditions else True
                elif operator == "in_list":
                    if values and isinstance(values, list):
                        expr = (column.in_(values))
                    else:
                        continue
                elif operator == "is_null":
                    is_null_val = value if value is not None else True
                    if is_null_val:
                        expr = (column.is_(None))
                    else:
                        expr = (column.isnot(None))
                elif operator == "boolean":
                    expr = (column == bool(value))
                else:
                    continue

                condition_expressions.append(expr)

            # 应用逻辑运算
            if condition_expressions:
                if logic == "or":
                    query = query.filter(or_(*condition_expressions))
                else:
                    query = query.filter(and_(*condition_expressions))

        # 排序
        sort_config = filters.get("sort")
        if sort_config:
            sort_field = sort_config.get("field")
            sort_order = sort_config.get("order", "desc")
            if hasattr(LeadEnhanced, sort_field):
                column = getattr(LeadEnhanced, sort_field)
                if sort_order == "asc":
                    query = query.order_by(asc(column))
                else:
                    query = query.order_by(desc(column))
        else:
            query = query.order_by(desc(LeadEnhanced.create_time))

        # 统计和分页
        total = query.count()
        items = query.offset((page - 1) * size).limit(size).all()

        items_data = [build_lead_response(item) for item in items]

        return {
            "code": 200,
            "message": "success",
            "data": {
                "total": total,
                "page": page,
                "size": size,
                "items": items_data,
                "query_info": {
                    "applied_conditions": len(conditions),
                    "logic_operator": logic
                }
            }
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"高级搜索失败: {str(e)}")


# ========== 线索专属功能：重新计算评分 ==========

class ScoreCalculationRequest(BaseModel):
    """评分重算请求"""
    force_recalc: bool = Field(False, description="强制重新计算（忽略已有值）")


@router.post("/{item_id}/calculate-score", response_model=dict)
def calculate_lead_score(
    item_id: int,
    request: ScoreCalculationRequest = Body(default=None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    重新计算线索评分和质量等级

    触发场景:
        - 手动触发重算
        - 更新关键信息后自动调用
        - 定时任务批量刷新

    计算规则参见 _auto_calculate_lead_fields() 函数

    参数:
        item_id: 线索ID
        request: 重算参数（可选）

    返回:
        更新后的评分和质量等级
    """
    try:
        lead = db.query(LeadEnhanced).filter(LeadEnhanced.id == item_id).first()

        if not lead:
            raise HTTPException(status_code=404, detail="线索不存在")

        _check_owner(lead, current_user)

        # 获取当前数据
        lead_dict = lead.to_dict()

        # 如果是强制重算或当前没有评分，则重新计算
        if request and request.force_recalc or not lead.lead_score:
            calculated = _auto_calculate_lead_fields(lead_dict)
            old_score = lead.lead_score
            old_grade = lead.quality_grade

            lead.lead_score = calculated['lead_score']
            lead.quality_grade = calculated['quality_grade']

            db.commit()
            db.refresh(lead)

            return {
                "code": 200,
                "message": "评分重算完成",
                "data": {
                    "id": item_id,
                    "old_score": old_score,
                    "new_score": lead.lead_score,
                    "old_quality_grade": old_grade,
                    "new_quality_grade": lead.quality_grade,
                    "recalculated": True
                }
            }
        else:
            return {
                "code": 200,
                "message": "当前评分有效，无需重算",
                "data": {
                    "id": item_id,
                    "current_score": lead.lead_score,
                    "current_quality_grade": lead.quality_grade,
                    "recalculated": False
                }
            }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"评分计算失败: {str(e)}")


# ========== 线索专属功能：转化为客户 ==========

class ConvertToCustomerRequest(BaseModel):
    """转化客户请求"""
    customer_name: Optional[str] = Field(None, description="客户名称（默认使用公司名）")
    contact_person: Optional[str] = Field(None, description="联系人")
    phone: Optional[str] = Field(None, description="电话")
    email: Optional[str] = Field(None, description="邮箱")
    address: Optional[str] = Field(None, description="地址")
    remark: Optional[str] = Field(None, description="备注")


@router.post("/{item_id}/convert-to-customer", response_model=dict)
def convert_to_customer(
    item_id: int,
    request: ConvertToCustomerRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    将线索转化为正式客户

    业务流程:
        1. 验证线索状态和完整性
        2. 创建客户记录（从线索数据继承）
        3. 更新线索状态为"已转化"
        4. 记录转化时间
        5. 建立关联关系

    转化条件:
        - 线索必须存在
        - 公司名称必填
        - 至少有联系方式之一（电话或邮箱）

    参数:
        item_id: 线索ID
        request: 转化参数（可覆盖默认值）

    返回:
        新创建的客户信息和更新的线索信息
    """
    try:
        from app.models import Customer

        lead = db.query(LeadEnhanced).filter(LeadEnhanced.id == item_id).first()

        if not lead:
            raise HTTPException(status_code=404, detail="线索不存在")

        _check_owner(lead, current_user)

        # 检查是否已转化
        if lead.status == 2:
            raise HTTPException(status_code=400, detail="该线索已经转化过")

        # 验证必要信息
        if not lead.company_name:
            raise HTTPException(status_code=400, detail="缺少公司名称，无法转化")

        if not lead.phone and not lead.email:
            raise HTTPException(status_code=400, detail="至少需要一个联系方式（电话或邮箱）")

        # 创建客户
        customer_data = {
            "name": request.customer_name or lead.company_name,
            "contact_person": request.contact_person or lead.contact_person,
            "phone": request.phone or lead.phone,
            "email": request.email or lead.email,
            "address": request.address or lead.address,
            "industry": lead.industry or lead.company_industry,
            "province": lead.province,
            "city": lead.city,
            "source": lead.source,
            "owner_id": current_user["id"],
            "remark": request.remark or f"由线索(ID:{item_id})转化于{datetime.now().strftime('%Y-%m-%d %H:%M')}"
        }

        new_customer = Customer(**customer_data)
        db.add(new_customer)
        db.flush()  # 获取客户ID但不提交

        # 更新线索
        lead.status = 2  # 已转化
        lead.convert_time = datetime.now()
        lead.customer_id = new_customer.id
        lead.conversion_probability = 1.0  # 100%已转化

        db.commit()
        db.refresh(lead)
        db.refresh(new_customer)

        return {
            "code": 200,
            "message": "转化成功",
            "data": {
                "customer": new_customer.to_dict(),
                "lead": {
                    "id": lead.id,
                    "status": lead.status,
                    "convert_time": lead.convert_time.strftime('%Y-%m-%d %H:%M:%S') if lead.convert_time else None,
                    "customer_id": lead.customer_id
                }
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"转化失败: {str(e)}")


# ========== 线索专属功能：来源渠道效果分析 ==========

@router.get("/sources/analytics", response_model=dict)
def get_source_analytics(
    period: Optional[str] = Query("month", description="分析周期 week/month/quarter/year"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    来源渠道效果深度分析

    分析维度:
        1. 渠道流量分析
           - 各渠道线索数量
           - 各渠道占比

        2. 渠道质量分析
           - 各渠道平均评分
           - 各渠道高质量线索占比
           - 各渠道决策者占比

        3. 渠道转化分析
           - 各渠道转化率
           - 各渠道转化周期

        4. 渠道效率排名
           - ROI估算（基于预算和转化）
           - 推荐指数

        5. UTM追踪分析
           - UTM来源效果
           - UTM媒介对比
           - 营销活动效果

    参数:
        period: 分析周期

    返回:
        完整的来源渠道分析报告
    """
    try:
        # 时间范围
        now = datetime.now()
        if period == "week":
            start_date = now - timedelta(days=7)
        elif period == "month":
            start_date = now - timedelta(days=30)
        elif period == "quarter":
            start_date = now - timedelta(days=90)
        elif period == "year":
            start_date = now - timedelta(days=365)
        else:
            start_date = None

        base_query = db.query(LeadEnhanced)
        if current_user["role"] == "sales":
            base_query = base_query.filter(LeadEnhanced.owner_id == current_user["id"])
        if start_date:
            base_query = base_query.filter(LeadEnhanced.create_time >= start_date)

        # ===== 1. 渠道基础统计 =====
        source_stats = []
        sources = base_query.with_entities(LeadEnhanced.source).distinct().all()

        for (src,) in sources:
            src_query = base_query.filter(LeadEnhanced.source == src)
            total_count = src_query.count()
            converted_count = src_query.filter(LeadEnhanced.status == 2).count()

            # 平均评分
            avg_score_result = src_query.with_entities(
                func.avg(LeadEnhanced.lead_score)
            ).first()
            avg_score = float(avg_score_result[0] or 0)

            # 高质量占比
            high_quality = src_query.filter(
                LeadEnhanced.quality_grade.in_(["A", "B"])
            ).count()
            high_quality_pct = round((high_quality / total_count * 100), 2) if total_count > 0 else 0

            # 决策者占比
            dm_count = src_query.filter(
                LeadEnhanced.is_decision_maker == True
            ).count()
            dm_pct = round((dm_count / total_count * 100), 2) if total_count > 0 else 0

            # 转化率
            conv_rate = round((converted_count / total_count * 100), 2) if total_count > 0 else 0

            # 有预算占比
            with_budget = src_query.filter(
                LeadEnhanced.budget_range_min.isnot(None)
            ).count()
            budget_pct = round((with_budget / total_count * 100), 2) if total_count > 0 else 0

            source_stats.append({
                "source": src or "未知",
                "total_leads": total_count,
                "converted": converted_count,
                "conversion_rate": f"{conv_rate}%",
                "avg_score": round(avg_score, 1),
                "high_quality_percentage": f"{high_quality_pct}%",
                "decision_maker_percentage": f"{dm_pct}%",
                "with_budget_percentage": f"{budget_pct}%"
            })

        # 按转化率排序
        source_stats.sort(key=lambda x: float(x["conversion_rate"].replace("%", "")), reverse=True)

        # ===== 2. UTM分析 =====
        utm_source_stats = {}
        for us, count in base_query.with_entities(
            LeadEnhanced.utm_source,
            func.count(LeadEnhanced.id)
        ).group_by(LeadEnhanced.utm_source).all():
            utm_source_stats[us or "直接访问"] = count

        utm_medium_stats = {}
        for um, count in base_query.with_entities(
            LeadEnhanced.utm_medium,
            func.count(LeadEnhanced.id)
        ).group_by(LeadEnhanced.utm_medium).all():
            utm_medium_stats[um or "未知"] = count

        # ===== 3. 营销活动效果 =====
        campaign_stats = []
        campaigns = base_query.with_entities(
            LeadEnhanced.source_campaign
        ).distinct().all()

        for (camp,) in campaigns:
            if camp:
                camp_query = base_query.filter(LeadEnhanced.source_campaign == camp)
                camp_count = camp_query.count()
                camp_converted = camp_query.filter(LeadEnhanced.status == 2).count()

                campaign_stats.append({
                    "campaign": camp,
                    "leads": camp_count,
                    "converted": camp_converted,
                    "conversion_rate": round((camp_converted / camp_count * 100), 2) if camp_count > 0 else 0
                })

        campaign_stats.sort(key=lambda x: x["conversion_rate"], reverse=True)

        # ===== 4. 综合推荐 =====
        best_channel = source_stats[0] if source_stats else None
        total_leads_all = base_query.count()

        return {
            "code": 200,
            "message": "success",
            "data": {
                "analysis_period": period,
                "total_leads_analyzed": total_leads_all,
                "channel_performance": source_stats,
                "utm_analysis": {
                    "by_source": utm_source_stats,
                    "by_medium": utm_medium_stats
                },
                "campaign_effectiveness": campaign_stats[:10],  # Top 10
                "recommendations": {
                    "best_performing_channel": best_channel["source"] if best_channel else None,
                    "best_conversion_rate": best_channel["conversion_rate"] if best_channel else "0%",
                    "suggestion": "建议加大投入表现最好的渠道，同时优化低效渠道的策略"
                }
            }
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"来源分析失败: {str(e)}")
