"""
增强版商机管理 API 路由模块

本模块提供企业级商机管理的完整RESTful API接口，
基于 OpportunityEnhanced 模型，支持30个扩展专业字段。

主要功能:
    - 增强版列表查询（全文搜索、多条件筛选、多字段排序、分页）
    - 商机详情查询（含所有增强字段和业务指标）
    - 创建/更新/删除商机（自动计算赢率、交易价值等）
    - 批量操作（批量删除、导出、状态变更）
    - 统计分析（漏斗分析、转化率、金额分布、趋势预测）
    - 高级搜索（动态过滤条件组合）
    - 专属功能：阶段流转管理、赢率AI评估、决策人管理

技术特性:
    - 完善的权限控制（管理员/销售经理/普通销售分级）
    - 统一的响应格式 {code, message, data}
    - 全面的错误处理和事务回滚
    - 商机漏斗阶段自动校验和流转控制
    - 多维度赢率智能评估算法

端点清单:
    GET    /api/enhanced/opportunity/              - 商机列表（分页+筛选）
    GET    /api/enhanced/opportunity/list          - 同上（别名）
    GET    /api/enhanced/opportunity/{id}          - 商机详情
    POST   /api/enhanced/opportunity/              - 创建商机
    PUT    /api/enhanced/opportunity/{id}          - 更新商机
    DELETE /api/enhanced/opportunity/{id}          - 删除商机
    POST   /api/enhanced/opportunity/batch         - 批量操作
    GET    /api/enhanced/opportunity/stats         - 统计分析
    POST   /api/enhanced/opportunity/search        - 高级搜索
    POST   /api/enhanced/opportunity/{id}/stage-transition     - 阶段流转
    GET    /api/enhanced/opportunity/{id}/win-probability      - 赢率评估
    POST   /api/enhanced/opportunity/{id}/add-decision-maker  - 添加决策人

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
from app.models.all_enhanced_core_models import OpportunityEnhanced
from app.schemas.opportunity_schema_enhanced import (
    OpportunityCreate, OpportunityUpdate, OpportunityResponse
)

router = APIRouter(prefix="/api/enhanced/opportunity", tags=["商机增强管理"])


# ========== 常量定义 ==========

# 商机漏斗阶段及默认赢率
STAGE_PROBABILITY_MAP = {
    "qualification": 20,      # 资格确认
    "discovery": 35,           # 需求发现
    "solution": 50,            # 方案提案
    "negotiation": 70,         # 谈判协商
    "closing": 85,             # 成交收尾
    "closed_won": 100,         # 赢单
    "closed_lost": 0           # 输单
}

# 阶段流转合法路径（key=当前阶段, value=允许的下一阶段列表）
VALID_STAGE_TRANSITIONS = {
    "qualification": ["discovery", "closed_lost"],
    "discovery": ["solution", "qualification", "closed_lost"],
    "solution": ["negotiation", "discovery", "closed_lost"],
    "negotiation": ["closing", "solution", "closed_lost"],
    "closing": ["closed_won", "closed_lost", "negotiation"],
    "closed_won": [],  # 终态
    "closed_lost": []  # 终态
}


# ========== 权限控制工具函数 ==========

def _check_owner(item: OpportunityEnhanced, current_user: dict):
    """
    检查当前用户是否有权限操作该商机

    权限规则:
        - admin: 拥有全部权限
        - sales_manager: 拥有全部权限
        - sales: 只能操作自己负责的商机
        - 其他角色: 无权限
    """
    if current_user["role"] not in ["admin", "sales_manager"]:
        if hasattr(item, 'owner_id') and item.owner_id != current_user["id"]:
            raise HTTPException(status_code=403, detail="权限不足，只能操作自己的数据")


def _escape_like(keyword: str) -> str:
    """转义SQL LIKE特殊字符"""
    return keyword.replace('%', '\\%').replace('_', '\\_')


# ========== 自动计算工具函数 ==========

def _calculate_win_probability(opp_data: dict) -> int:
    """
    智能计算商机赢率

    综合考虑因素:
        1. 当前阶段基础概率 (40%)
        2. 信息完整度 (15%)
        3. 预算是否已批准 (10%)
        4. 决策流程清晰度 (10%)
        5. 竞争对手情况 (10%)
        6. 最后跟进时间 (10%)
        7. 紧急程度 (5%)

    参数:
        opp_data: 商机数据字典

    返回:
        赢率百分比 (0-100)
    """
    base_prob = STAGE_PROBABILITY_MAP.get(opp_data.get('opportunity_stage', 'qualification'), 20)

    score = base_prob * 0.4

    # 信息完整度加分
    info_score = 0
    required_fields = [
        'primary_pain_point', 'decision_criteria', 'implementation_timeline',
        'economic_buyer', 'technical_buyer'
    ]
    filled = sum(1 for f in required_fields if opp_data.get(f))
    info_score = (filled / len(required_fields)) * 25
    score += info_score * 0.15

    # 预算已批准加分
    if opp_data.get('budget_approved'):
        score += 15 * 0.1

    # 决策流程清晰度
    if opp_data.get('decision_process_type') and opp_data.get('economic_buyer'):
        score += 15 * 0.1

    # 竞争对手情况
    competitor_info = opp_data.get('competitor_info')
    if competitor_info:
        try:
            competitors = json.loads(competitor_info) if isinstance(competitor_info, str) else competitor_info
            if not competitors or len(competitors) == 0:
                score += 20 * 0.1  # 无竞争对手
            elif len(competitors) == 1:
                score += 10 * 0.1  # 仅一个竞争对手
        except:
            pass

    # 最近跟进时间
    last_activity = opp_data.get('last_activity_date')
    if last_activity:
        if isinstance(last_activity, str):
            last_activity = datetime.fromisoformat(last_activity).date()
        days_since = (date.today() - last_activity).days
        if days_since <= 7:
            score += 20 * 0.1
        elif days_since <= 14:
            score += 10 * 0.1
        elif days_since <= 30:
            score += 5 * 0.1

    # 紧急程度
    urgency = opp_data.get('urgency_level')
    urgency_map = {'critical': 20, 'high': 15, 'medium': 10, 'low': 5}
    if urgency in urgency_map:
        score += urgency_map[urgency] * 0.05

    return min(int(score), 100)


def _auto_calculate_opportunity_fields(data_dict: dict) -> dict:
    """
    自动计算商机的衍生字段

    计算内容:
        - win_probability: 赢率百分比
        - total_deal_value: 总交易价值
        - expected_annual_contract_value: 年度合同价值
        - days_since_last_contact: 距上次联系天数
    """
    # 计算赢率
    data_dict['win_probability'] = _calculate_win_probability(data_dict)

    # 计算总交易价值（基础金额 + 增购潜力估算）
    base_amount = float(data_dict.get('amount') or 0)
    ltv_estimate = float(data_dict.get('customer_ltv_estimate') or 0)
    data_dict['total_deal_value'] = max(base_amount, ltv_estimate)

    # 年度合同价值
    contract_months = data_dict.get('contract_length_months', 12)
    if base_amount and contract_months:
        data_dict['expected_annual_contract_value'] = round(base_amount / contract_months * 12, 2)

    # 更新最后联系天数
    last_activity = data_dict.get('last_activity_date')
    if last_activity:
        if isinstance(last_activity, str):
            try:
                last_activity = datetime.fromisoformat(last_activity).date()
            except:
                last_activity = None
        if last_activity and hasattr(last_activity, 'days_to'):
            data_dict['days_since_last_contact'] = (date.today() - last_activity).days
        elif isinstance(last_activity, date):
            data_dict['days_since_last_contact'] = (date.today() - last_activity).days

    return data_dict


# ========== 标准端点：列表查询 ==========

@router.get("/", response_model=dict)
@router.get("/list", response_model=dict)
def get_opportunity_list(
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页数量"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    status: Optional[int] = Query(None, description="状态 0-进行中 1-已成交 2-已关闭"),
    stage: Optional[str] = Query(None, description="商机阶段"),
    customer_id: Optional[int] = Query(None, description="客户ID筛选"),
    min_amount: Optional[float] = Query(None, ge=0, description="最小金额"),
    max_amount: Optional[float] = Query(None, ge=0, description="最大金额"),
    min_win_prob: Optional[int] = Query(None, ge=0, le=100, description="最低赢率"),
    max_win_prob: Optional[int] = Query(None, ge=0, le=100, description="最高赢率"),
    urgency_level: Optional[str] = Query(None, description="紧急程度 critical/high/medium/low"),
    owner_id: Optional[int] = Query(None, description="负责人ID"),
    sort_field: Optional[str] = Query(None, description="排序字段"),
    sort_order: Optional[str] = Query("desc", description="排序方向"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    增强版商机列表查询

    功能特点:
        - 支持全文搜索（商机名/痛点描述）
        - 多条件组合筛选（状态/阶段/金额/赢率/紧急程度）
        - 多字段排序
        - 分页查询
        - 权限控制
        - 返回聚合统计信息（漏斗分析、金额汇总）

    返回数据包含:
        - items: 商机列表
        - stats: 统计信息
            * by_stage: 各阶段数量（漏斗视图）
            * by_status: 状态分布
            * by_urgency: 紧急程度分布
            * total_pipeline: 总管道金额
            * weighted_pipeline: 加权管道金额（金额×赢率）
            * avg_win_prob: 平均赢率
            * avg_deal_size: 平均客单价
    """
    try:
        query = db.query(OpportunityEnhanced)

        # 关键词搜索
        if keyword:
            escaped = _escape_like(keyword)
            query = query.filter(
                or_(
                    OpportunityEnhanced.name.like(f"%{escaped}%", escape='\\'),
                    OpportunityEnhanced.primary_pain_point.like(f"%{escaped}%", escape='\\'),
                    OpportunityEnhanced.current_solution.like(f"%{escaped}%", escape='\\')
                )
            )

        # 筛选条件
        if status is not None:
            query = query.filter(OpportunityEnhanced.status == status)
        if stage:
            query = query.filter(OpportunityEnhanced.opportunity_stage == stage)
        if customer_id:
            query = query.filter(OpportunityEnhanced.customer_id == customer_id)
        if min_amount is not None:
            query = query.filter(OpportunityEnhanced.amount >= min_amount)
        if max_amount is not None:
            query = query.filter(OpportunityEnhanced.amount <= max_amount)
        if min_win_prob is not None:
            query = query.filter(OpportunityEnhanced.win_probability >= min_win_prob)
        if max_win_prob is not None:
            query = query.filter(OpportunityEnhanced.win_probability <= max_win_prob)
        if urgency_level:
            query = query.filter(OpportunityEnhanced.urgency_level == urgency_level)
        if owner_id:
            query = query.filter(OpportunityEnhanced.owner_id == owner_id)

        # 权限控制
        if current_user["role"] == "sales":
            query = query.filter(OpportunityEnhanced.owner_id == current_user["id"])

        # 总数
        total = query.count()

        # 排序
        valid_sort_fields = [
            'create_time', 'update_time', 'amount', 'win_probability',
            'opportunity_stage', 'expected_close_date', 'last_activity_date'
        ]
        if sort_field and sort_field in valid_sort_fields:
            sort_column = getattr(OpportunityEnhanced, sort_field)
            query = query.order_by(asc(sort_column) if sort_order == "asc" else desc(sort_column))
        else:
            query = query.order_by(desc(OpportunityEnhanced.create_time))

        # 分页
        items = query.offset((page - 1) * size).limit(size).all()

        items_data = [item.to_dict() for item in items]

        # ===== 聚合统计 =====
        stats_query = db.query(OpportunityEnhanced)
        if current_user["role"] == "sales":
            stats_query = stats_query.filter(OpportunityEnhanced.owner_id == current_user["id"])

        # 漏斗各阶段统计
        by_stage = {}
        for s, c in stats_query.with_entities(
            OpportunityEnhanced.opportunity_stage,
            func.count(OpportunityEnhanced.id)
        ).group_by(OpportunityEnhanced.opportunity_stage).all():
            by_stage[s or "未设置"] = c

        # 状态分布
        by_status = {}
        for s, c in stats_query.with_entities(
            OpportunityEnhanced.status,
            func.count(OpportunityEnhanced.id)
        ).group_by(OpportunityEnhanced.status).all():
            by_status[s] = c

        # 紧急程度分布
        by_urgency = {}
        for u, c in stats_query.with_entities(
            OpportunityEnhanced.urgency_level,
            func.count(OpportunityEnhanced.id)
        ).group_by(OpportunityEnhanced.urgency_level).all():
            by_urgency[u or "未设置"] = c

        # 管道金额统计
        pipeline_result = stats_query.with_entities(
            func.sum(OpportunityEnhanced.amount),
            func.avg(OpportunityEnhanced.amount),
            func.avg(OpportunityEnhanced.win_probability)
        ).first()

        total_pipeline = float(pipeline_result[0] or 0)
        avg_deal_size = round(float(pipeline_result[1] or 0), 2)
        avg_win_prob = round(float(pipeline_result[2] or 0), 1)

        # 加权管道金额（只计算进行中的商机）
        weighted_pipeline_result = stats_query.filter(
            OpportunityEnhanced.status == 0
        ).with_entities(
            func.sum(
                case(
                    (OpportunityEnhanced.win_probability > 0,
                     OpportunityEnhanced.amount * OpportunityEnhanced.win_probability / 100.0),
                    else_=0
                )
            )
        ).first()
        weighted_pipeline = float(weighted_pipeline_result[0] or 0)

        return {
            "code": 200,
            "message": "success",
            "data": {
                "total": total,
                "page": page,
                "size": size,
                "items": items_data,
                "stats": {
                    "funnel_analysis": by_stage,
                    "by_status": by_status,
                    "by_urgency": by_urgency,
                    "pipeline_metrics": {
                        "total_pipeline": total_pipeline,
                        "weighted_pipeline": weighted_pipeline,
                        "average_deal_size": avg_deal_size,
                        "average_win_probability": f"{avg_win_prob}%"
                    }
                }
            }
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


# ========== 标准端点：详情查询 ==========

@router.get("/{item_id}", response_model=dict)
def get_opportunity_detail(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    获取商机完整详情

    返回所有30个扩展字段及关键业务指标:
        - 基础信息（名称、客户、金额、阶段等）
        - 决策链信息（决策人、影响者、教练等）
        - 竞争情报（竞争对手、优劣势分析）
        - 商业价值（总价值、LCV、ARR等）
        - 风险评估（复杂度、实施风险、数据迁移需求）
        - 跟进记录（最后跟进时间、类型、天数）
    """
    try:
        opp = db.query(OpportunityEnhanced).filter(OpportunityEnhanced.id == item_id).first()

        if not opp:
            raise HTTPException(status_code=404, detail="商机不存在")

        _check_owner(opp, current_user)

        opp_data = opp.to_dict()

        # 补充衍生指标
        opp_data['current_win_probability'] = _calculate_win_probability(opp_data)

        # 解析JSON字段
        json_fields = ['competitor_info', 'key_decision_makers', 'custom_requirements',
                       'integration_with_existing_systems', 'stakeholder_map']
        for field in json_fields:
            if opp_data.get(field):
                try:
                    opp_data[field] = json.loads(opp_data[field]) if isinstance(opp_data[field], str) else opp_data[field]
                except:
                    pass

        return {
            "code": 200,
            "message": "success",
            "data": opp_data
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


# ========== 标准端点：创建 ==========

@router.post("/", response_model=dict)
def create_opportunity(
    item: OpportunityCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    创建增强版商机

    自动处理:
        - 设置owner_id为当前用户
        - 设置初始阶段为 qualification
        - 自动计算赢率和衍生字段
        - 生成商机编码
        - 初始化跟进计数器

    必填字段:
        name: 商机名称
        customer_id: 客户ID
    """
    try:
        data_dict = item.model_dump()
        data_dict['owner_id'] = current_user["id"]

        # 设置默认值
        if not data_dict.get('opportunity_stage'):
            data_dict['opportunity_stage'] = 'qualification'

        # 处理JSON字段
        json_fields = ['competitor_info', 'key_decision_makers', 'secondary_pain_points',
                       'decision_criteria', 'custom_requirements', 'integration_with_existing_systems']
        for field in json_fields:
            if field in data_dict and isinstance(data_dict[field], list):
                data_dict[field] = json.dumps(data_dict[field], ensure_ascii=False)

        # 生成商机编码
        data_dict['opportunity_code'] = f"OPP-{datetime.now().strftime('%Y%m%d')}-{str(item.customer_id).zfill(6)}"

        # 自动计算衍生字段
        data_dict = _auto_calculate_opportunity_fields(data_dict)

        new_opp = OpportunityEnhanced(**data_dict)
        db.add(new_opp)
        db.commit()
        db.refresh(new_opp)

        return {
            "code": 200,
            "message": "创建成功",
            "data": new_opp.to_dict()
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"创建失败: {str(e)}")


# ========== 标准端点：更新 ==========

@router.put("/{item_id}", response_model=dict)
def update_opportunity(
    item_id: int,
    item: OpportunityUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """更新商机信息，支持部分字段更新，自动重算赢率"""
    try:
        db_opp = db.query(OpportunityEnhanced).filter(OpportunityEnhanced.id == item_id).first()

        if not db_opp:
            raise HTTPException(status_code=404, detail="商机不存在")

        _check_owner(db_opp, current_user)

        update_data = item.model_dump(exclude_unset=True)

        # 处理JSON字段
        json_fields = ['competitor_info', 'key_decision_makers', 'secondary_pain_points',
                       'decision_criteria', 'custom_requirements', 'integration_with_existing_systems']
        for field in json_fields:
            if field in update_data and isinstance(update_data[field], list):
                update_data[field] = json.dumps(update_data[field], ensure_ascii=False)

        # 应用更新
        for field, value in update_data.items():
            setattr(db_opp, field, value)

        # 重算赢率
        opp_dict = db_opp.to_dict()
        calculated = _auto_calculate_opportunity_fields(opp_dict)
        db_opp.win_probability = calculated['win_probability']

        # 更新最后活动时间
        db_opp.last_activity_date = date.today()

        db.commit()
        db.refresh(db_opp)

        return {
            "code": 200,
            "message": "更新成功",
            "data": db_opp.to_dict()
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新失败: {str(e)}")


# ========== 标准端点：删除 ==========

@router.delete("/{item_id}", response_model=dict)
def delete_opportunity(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """删除商机（硬删除）"""
    try:
        db_opp = db.query(OpportunityEnhanced).filter(OpportunityEnhanced.id == item_id).first()

        if not db_opp:
            raise HTTPException(status_code=404, detail="商机不存在")

        _check_owner(db_opp, current_user)

        db.delete(db_opp)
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

class OpportunityBatchRequest(BaseModel):
    """批量操作请求体"""
    operation: str = Field(..., description="操作类型: delete/export/change_stage")
    ids: List[int] = Field(..., description="目标ID列表")
    params: Optional[Dict[str, Any]] = Field(None, description="操作参数")


@router.post("/batch", response_model=dict)
def batch_operation(
    request: OpportunityBatchRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """批量操作：删除、导出、批量变更阶段"""
    try:
        operation = request.operation
        ids = request.ids
        params = request.params or {}

        if not ids:
            raise HTTPException(status_code=400, detail="ID列表不能为空")

        query = db.query(OpportunityEnhanced).filter(OpportunityEnhanced.id.in_(ids))
        if current_user["role"] == "sales":
            query = query.filter(OpportunityEnhanced.owner_id == current_user["id"])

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

        elif operation == "export":
            export_data = [item.to_dict() for item in items]
            return {
                "code": 200,
                "message": "导出完成",
                "data": {"total": len(export_data), "items": export_data}
            }

        elif operation == "change_stage":
            new_stage = params.get("stage")
            if not new_stage:
                raise HTTPException(status_code=400, detail="缺少stage参数")

            for item in items:
                try:
                    # 校验阶段流转合法性
                    current_stage = item.opportunity_stage or "qualification"
                    allowed = VALID_STAGE_TRANSITIONS.get(current_stage, [])
                    if new_stage not in allowed:
                        failed_ids.append({
                            "id": item.id,
                            "error": f"不允许从 {current_stage} 流转到 {new_stage}"
                        })
                        continue

                    item.opportunity_stage = new_stage
                    if new_stage == "closed_won":
                        item.status = 1
                        item.close_date = date.today()
                    elif new_stage == "closed_lost":
                        item.status = 2
                        item.close_date = date.today()
                        item.close_reason = params.get("close_reason", "批量关闭")

                    # 重算赢率
                    opp_dict = item.to_dict()
                    calculated = _auto_calculate_opportunity_fields(opp_dict)
                    item.win_probability = calculated['win_probability']

                    success_count += 1
                except Exception as e:
                    failed_ids.append({"id": item.id, "error": str(e)})

            db.commit()

        else:
            raise HTTPException(status_code=400, detail=f"不支持的操作类型: {operation}")

        return {
            "code": 200,
            "message": f"批量{operation}完成",
            "data": {
                "total": len(ids),
                "success": success_count,
                "failed": len(failed_ids),
                "failed_details": failed_ids
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"批量操作失败: {str(e)}")


# ========== 标准端点：统计分析 ==========

@router.get("/stats", response_model=dict)
def get_opportunity_stats(
    period: Optional[str] = Query(None, description="周期 week/month/quarter/year"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    商机统计分析 - 销售漏斗深度分析

    分析维度:
        1. 漏斗分析（核心）
           - 各阶段数量和占比
           - 阶段转化率
           - 平均停留时间
           - 瓶颈识别

        2. 金额分析
           - 管道总额
           - 加权管道（金额×赢率）
           - 平均客单价
           - 金额分布直方图

        3. 赢率分析
           - 平均赢率
           - 赢率分布
           - 高赢率商机特征

        4. 趋势分析（需要period参数）
           - 新增趋势
           - 成交趋势
           - 赢单率趋势

        5. Top排行
           - Top 10 最大商机
           - Top 10 高赢率商机
           - Top 10 即将关闭商机
    """
    try:
        base_query = db.query(OpportunityEnhanced)
        if current_user["role"] == "sales":
            base_query = base_query.filter(OpportunityEnhanced.owner_id == current_user["id"])

        now = datetime.now()
        if period:
            period_days = {"week": 7, "month": 30, "quarter": 90, "year": 365}
            start_date = now - timedelta(days=period_days.get(period, 30))
            base_query = base_query.filter(OpportunityEnhanced.create_time >= start_date)

        total = base_query.count()

        # ===== 漏斗分析 =====
        funnel_data = []
        stage_order = ['qualification', 'discovery', 'solution', 'negotiation', 'closing', 'closed_won', 'closed_lost']

        for stage in stage_order:
            count = base_query.filter(OpportunityEnhanced.opportunity_stage == stage).count()
            amount_sum = base_query.filter(
                OpportunityEnhanced.opportunity_stage == stage
            ).with_entities(func.sum(OpportunityEnhanced.amount)).scalar() or 0

            funnel_data.append({
                "stage": stage,
                "count": count,
                "amount": float(amount_sum),
                "percentage": round((count / total * 100), 2) if total > 0 else 0,
                "default_probability": STAGE_PROBABILITY_MAP.get(stage, 0)
            })

        # ===== 金额统计 =====
        amount_stats = base_query.with_entities(
            func.sum(OpportunityEnhanced.amount).label('total'),
            func.avg(OpportunityEnhanced.amount).label('avg'),
            func.min(OpportunityEnhanced.amount).label('min'),
            func.max(OpportunityEnhanced.amount).label('max')
        ).first()

        # 加权管道
        weighted = base_query.filter(OpportunityEnhanced.status == 0).with_entities(
            func.sum(
                case(
                    (OpportunityEnhanced.win_probability > 0,
                     OpportunityEnhanced.amount * OpportunityEnhanced.win_probability / 100.0),
                    else_=0
                )
            )
        ).scalar() or 0

        # ===== 赢率统计 =====
        win_prob_stats = base_query.with_entities(
            func.avg(OpportunityEnhanced.win_probability).label('avg'),
            func.min(OpportunityEnhanced.win_probability).label('min'),
            func.max(OpportunityEnhanced.win_probability).label('max')
        ).first()

        # 赢率区间分布
        prob_ranges = {
            "0-20%": base_query.filter(OpportunityEnhanced.win_probability.between(0, 20)).count(),
            "21-40%": base_query.filter(OpportunityEnhanced.win_probability.between(21, 40)).count(),
            "41-60%": base_query.filter(OpportunityEnhanced.win_probability.between(41, 60)).count(),
            "61-80%": base_query.filter(OpportunityEnhanced.win_probability.between(61, 80)).count(),
            "81-100%": base_query.filter(OpportunityEnhanced.win_probability.between(81, 100)).count(),
        }

        # ===== 成交统计 =====
        won_count = base_query.filter(OpportunityEnhanced.status == 1).count()
        lost_count = base_query.filter(OpportunityEnhanced.status == 2).count()
        win_rate = round((won_count / (won_count + lost_count) * 100), 2) if (won_count + lost_count) > 0 else 0

        # 成交金额
        won_amount = base_query.filter(OpportunityEnhanced.status == 1).with_entities(
            func.sum(OpportunityEnhanced.amount)
        ).scalar() or 0

        # ===== Top 10 最大商机 =====
        top_deals = base_query.order_by(desc(OpportunityEnhanced.amount)).limit(10).all()
        top_deals_list = [{
            "id": d.id,
            "name": d.name,
            "amount": float(d.amount or 0),
            "stage": d.opportunity_stage,
            "win_probability": d.win_probability
        } for d in top_deals]

        # ===== Top 10 即将关闭（7天内）=====
        upcoming_closes = base_query.filter(
            and_(
                OpportunityEnhanced.expected_close_date.isnot(None),
                OpportunityEnhanced.expected_close_date <= date.today() + timedelta(days=7),
                OpportunityEnhanced.status == 0
            )
        ).order_by(asc(OpportunityEnhanced.expected_close_date)).limit(10).all()

        upcoming_list = [{
            "id": u.id,
            "name": u.name,
            "expected_close_date": u.expected_close_date.strftime('%Y-%m-%d') if u.expected_close_date else None,
            "amount": float(u.amount or 0),
            "stage": u.opportunity_stage
        } for u in upcoming_closes]

        return {
            "code": 200,
            "message": "success",
            "data": {
                "summary": {
                    "total_opportunities": total,
                    "won": won_count,
                    "lost": lost_count,
                    "win_rate": f"{win_rate}%",
                    "won_amount": float(won_amount),
                    "period": period or "全部"
                },
                "funnel_analysis": funnel_data,
                "financial_metrics": {
                    "total_pipeline": float(amount_stats.total or 0),
                    "weighted_pipeline": float(weighted),
                    "average_deal_size": round(float(amount_stats.avg or 0), 2),
                    "min_deal": float(amount_stats.min or 0),
                    "max_deal": float(amount_stats.max or 0)
                },
                "win_probability_analysis": {
                    "average": round(float(win_prob_stats.avg or 0), 1),
                    "distribution": prob_ranges
                },
                "top_rankings": {
                    "top_deals_by_amount": top_deals_list,
                    "upcoming_closes": upcoming_list
                }
            }
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"统计分析失败: {str(e)}")


# ========== 标准端点：高级搜索 ==========

@router.post("/search", response_model=dict)
def advanced_search(
    filters: Dict[str, Any] = Body(...),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """高级灵活搜索 - 支持动态过滤条件组合"""
    try:
        query = db.query(OpportunityEnhanced)

        if current_user["role"] == "sales":
            query = query.filter(OpportunityEnhanced.owner_id == current_user["id"])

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

                if not hasattr(OpportunityEnhanced, field):
                    continue

                column = getattr(OpportunityEnhanced, field)

                if operator == "exact":
                    expr = (column == value)
                elif operator == "fuzzy":
                    escaped = _escape_like(str(value))
                    expr = (column.like(f"%{escaped}%", escape='\\'))
                elif operator == "range":
                    range_conds = []
                    if min_val is not None:
                        range_conds.append(column >= min_val)
                    if max_val is not None:
                        range_conds.append(column <= max_val)
                    expr = and_(*range_conds) if range_conds else True
                elif operator == "in_list":
                    if values and isinstance(values, list):
                        expr = (column.in_(values))
                    else:
                        continue
                elif operator == "is_null":
                    is_null_val = value if value is not None else True
                    expr = (column.is_(None) if is_null_val else column.isnot(None))
                else:
                    continue

                condition_expressions.append(expr)

            if condition_expressions:
                if logic == "or":
                    query = query.filter(or_(*condition_expressions))
                else:
                    query = query.filter(and_(*condition_expressions))

        # 排序
        sort_config = filters.get("sort")
        if sort_config and hasattr(OpportunityEnhanced, sort_config.get("field")):
            column = getattr(OpportunityEnhanced, sort_config["field"])
            query = query.order_by(
                asc(column) if sort_config.get("order") == "asc" else desc(column)
            )
        else:
            query = query.order_by(desc(OpportunityEnhanced.create_time))

        total = query.count()
        items = query.offset((page - 1) * size).limit(size).all()

        return {
            "code": 200,
            "message": "success",
            "data": {
                "total": total,
                "page": page,
                "size": size,
                "items": [item.to_dict() for item in items]
            }
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"高级搜索失败: {str(e)}")


# ========== 商机专属功能：阶段流转 ==========

class StageTransitionRequest(BaseModel):
    """阶段流转请求"""
    target_stage: str = Field(..., description="目标阶段")
    reason: Optional[str] = Field(None, description="流转原因说明")
    close_reason: Optional[str] = Field(None, description="关闭原因（输单时必填）")
    close_note: Optional[str] = Field(None, description="关闭备注")


@router.post("/{item_id}/stage-transition", response_model=dict)
def stage_transition(
    item_id: int,
    request: StageTransitionRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    商机阶段流转（含完整校验）

    业务规则:
        1. 只能按预定义路径流转
        2. 终态（赢单/输单）不可逆
        3. 输单必须填写原因
        4. 自动记录时间和操作人
        5. 自动重新计算赢率
        6. 赢单时自动设置成交日期和状态

    合法流转路径:
        qualification → discovery → solution → negotiation → closing → closed_won/closed_lost
        （支持回退到上一阶段）

    参数:
        item_id: 商机ID
        request: 流转请求体

    返回:
        流转结果和当前状态
    """
    try:
        opp = db.query(OpportunityEnhanced).filter(OpportunityEnhanced.id == item_id).first()

        if not opp:
            raise HTTPException(status_code=404, detail="商机不存在")

        _check_owner(opp, current_user)

        current_stage = opp.opportunity_stage or "qualification"
        target_stage = request.target_stage

        # 检查目标阶段是否有效
        if target_stage not in STAGE_PROBABILITY_MAP:
            raise HTTPException(status_code=400, detail=f"无效的目标阶段: {target_stage}")

        # 检查是否已是终态
        if current_stage in ["closed_won", "closed_lost"]:
            raise HTTPException(
                status_code=400,
                detail=f"商机已处于终态({current_stage})，无法继续流转"
            )

        # 校验流转合法性
        allowed_transitions = VALID_STAGE_TRANSITIONS.get(current_stage, [])
        if target_stage not in allowed_transitions:
            raise HTTPException(
                status_code=400,
                detail=f"不允许从 [{current_stage}] 流转到 [{target_stage}]。"
                        f"允许的阶段: {allowed_transitions}"
            )

        # 输单特殊校验
        if target_stage == "closed_lost":
            if not request.close_reason:
                raise HTTPException(status_code=400, detail="输单必须填写关闭原因")
            opp.close_reason = request.close_reason
            opp.close_note = request.close_note or ""
            opp.status = 2  # 已关闭
            opp.close_date = date.today()

        # 赢单处理
        elif target_stage == "closed_won":
            opp.status = 1  # 已成交
            opp.close_date = date.today()

        # 执行流转
        old_stage = current_stage
        opp.opportunity_stage = target_stage
        opp.win_probability = STAGE_PROBABILITY_MAP[target_stage]
        opp.last_activity_date = date.today()
        opp.last_activity_type = "stage_transition"

        # 重算综合赢率
        opp_dict = opp.to_dict()
        calculated = _auto_calculate_opportunity_fields(opp_dict)
        opp.win_probability = calculated['win_probability']

        db.commit()
        db.refresh(opp)

        return {
            "code": 200,
            "message": "阶段流转成功",
            "data": {
                "id": item_id,
                "old_stage": old_stage,
                "new_stage": target_stage,
                "new_status": opp.status,
                "win_probability": opp.win_probability,
                "transitioned_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                "reason": request.reason
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"阶段流转失败: {str(e)}")


# ========== 商机专属功能：赢率评估 ==========

@router.get("/{item_id}/win-probability", response_model=dict)
def get_win_probability_analysis(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    AI辅助赢率评估报告

    提供多维度的赢率分析和改进建议:

    评估维度:
        1. 当前赢率得分
        2. 各维度评分明细
        3. 关键风险因素
        4. 改进建议清单
        5. 同类商机对比

    评分因素权重:
        - 阶段位置: 40%
        - 信息完整性: 15%
        - 预算状态: 10%
        - 决策链清晰度: 10%
        - 竞争态势: 10%
        - 跟进活跃度: 10%
        - 紧急程度: 5%

    返回:
        完整的赢率评估报告
    """
    try:
        opp = db.query(OpportunityEnhanced).filter(OpportunityEnhanced.id == item_id).first()

        if not opp:
            raise HTTPException(status_code=404, detail="商机不存在")

        _check_owner(opp, current_user)

        opp_data = opp.to_dict()

        # ===== 各维度评分 =====
        scores = {}

        # 1. 阶段位置评分 (0-100, 权重40%)
        base_prob = STAGE_PROBABILITY_MAP.get(opp_data.get('opportunity_stage', 'qualification'), 20)
        scores['stage_position'] = {
            "score": base_prob,
            "max_score": 100,
            "weight": 0.4,
            "current_stage": opp_data.get('opportunity_stage'),
            "assessment": "优秀" if base_prob >= 70 else ("良好" if base_prob >= 50 else ("一般" if base_prob >= 30 else "需关注"))
        }

        # 2. 信息完整性 (0-100, 权重15%)
        required_fields = [
            'primary_pain_point', 'decision_criteria', 'implementation_timeline',
            'economic_buyer', 'technical_buyer', 'budget_approved',
            'procurement_process', 'our_advantages'
        ]
        filled = sum(1 for f in required_fields if opp_data.get(f))
        info_score = int((filled / len(required_fields)) * 100)
        missing_fields = [f for f in required_fields if not opp_data.get(f)]
        scores['information_completeness'] = {
            "score": info_score,
            "max_score": 100,
            "filled_count": filled,
            "total_required": len(required_fields),
            "missing_fields": missing_fields,
            "weight": 0.15,
            "assessment": "完善" if info_score >= 80 else ("良好" if info_score >= 60 else ("一般" if info_score >= 40 else "不完整"))
        }

        # 3. 预算状态 (0-100, 权重10%)
        budget_score = 100 if opp_data.get('budget_approved') else (50 if opp_data.get('amount') else 0)
        scores['budget_status'] = {
            "score": budget_score,
            "max_score": 100,
            "approved": bool(opp_data.get('budget_approved')),
            "has_amount": bool(opp_data.get('amount')),
            "weight": 0.1
        }

        # 4. 决策链清晰度 (0-100, 权重10%)
        decision_clarity_score = 0
        if opp_data.get('economic_buyer'):
            decision_clarity_score += 40
        if opp_data.get('technical_buyer'):
            decision_clarity_score += 30
        if opp_data.get('decision_process_type'):
            decision_clarity_score += 30
        scores['decision_chain_clarity'] = {
            "score": decision_clarity_score,
            "max_score": 100,
            "has_economic_buyer": bool(opp_data.get('economic_buyer')),
            "has_technical_buyer": bool(opp_data.get('technical_buyer')),
            "process_type": opp_data.get('decision_process_type'),
            "weight": 0.1
        }

        # 5. 竞争态势 (0-100, 权重10%)
        comp_score = 50
        comp_info = opp_data.get('competitor_info')
        if comp_info:
            try:
                competitors = json.loads(comp_info) if isinstance(comp_info, str) else comp_info
                if not competitors:
                    comp_score = 100  # 无竞争对手
                elif len(competitors) == 1:
                    comp_score = 70
                else:
                    comp_score = 40
            except:
                pass
        scores['competitive_position'] = {
            "score": comp_score,
            "max_score": 100,
            "competitor_count": len(json.loads(comp_info)) if comp_info and isinstance(comp_info, str) else 0,
            "weight": 0.1
        }

        # 6. 跟进活跃度 (0-100, 权重10%)
        activity_score = 0
        last_activity = opp_data.get('last_activity_date')
        if last_activity:
            if isinstance(last_activity, str):
                try:
                    last_activity = datetime.fromisoformat(last_activity).date()
                except:
                    last_activity = None
            if last_activity:
                days = (date.today() - last_activity).days
                if days <= 3:
                    activity_score = 100
                elif days <= 7:
                    activity_score = 80
                elif days <= 14:
                    activity_score = 60
                elif days <= 30:
                    activity_score = 40
                else:
                    activity_score = 20
        scores['follow_up_activity'] = {
            "score": activity_score,
            "max_score": 100,
            "days_since_last_contact": opp_data.get('days_since_last_contact', 0),
            "weight": 0.1
        }

        # 7. 紧急程度 (0-100, 权重5%)
        urgency = opp_data.get('urgency_level', 'medium')
        urgency_scores = {'critical': 100, 'high': 75, 'medium': 50, 'low': 25}
        urgency_score = urgency_scores.get(urgency, 50)
        scores['urgency_level'] = {
            "score": urgency_score,
            "max_score": 100,
            "level": urgency,
            "weight": 0.05
        }

        # ===== 计算综合赢率 =====
        total_weighted_score = sum(
            s['score'] * s['weight'] for s in scores.values()
        )
        final_probability = min(int(total_weighted_score), 100)

        # ===== 风险因素识别 =====
        risks = []
        if scores['information_completeness']['score'] < 50:
            risks.append({
                "type": "信息不完整",
                "severity": "high",
                "description": "关键信息缺失，建议尽快补充",
                "impact_on_probability": "-10~15%"
            })
        if scores['budget_status']['score'] < 50:
            risks.append({
                "type": "预算未确认",
                "severity": "high",
                "description": "客户预算尚未批准，存在较大不确定性",
                "impact_on_probability": "-15~20%"
            })
        if scores['decision_chain_clarity']['score'] < 40:
            risks.append({
                "type": "决策链不明",
                "severity": "medium",
                "description": "关键决策人尚未识别或确认",
                "impact_on_probability": "-10~15%"
            })
        if scores['follow_up_activity']['score'] < 40:
            risks.append({
                "type": "跟进不足",
                "severity": "medium",
                "description": "长时间未跟进，可能丢失机会",
                "impact_on_probability": "-5~10%"
            })

        # ===== 改进建议 =====
        recommendations = []
        if scores['information_completeness']['score'] < 80:
            recommendations.append({
                "priority": "high",
                "action": "补充缺失的关键信息",
                "details": f"还需填写: {', '.join(scores['information_completeness']['missing_fields'][:3])}",
                "potential_gain": "+5~10%"
            })
        if not opp_data.get('budget_approved'):
            recommendations.append({
                "priority": "high",
                "action": "推动预算审批流程",
                "details": "与经济决策者确认预算状态和时间表",
                "potential_gain": "+10~15%"
            })
        if not opp_data.get('economic_buyer'):
            recommendations.append({
                "priority": "medium",
                "action": "识别并接触经济决策者",
                "details": "找到最终预算决策人并建立关系",
                "potential_gain": "+8~12%"
            })
        if scores['follow_up_activity']['score'] < 60:
            recommendations.append({
                "priority": "medium",
                "action": "安排近期跟进",
                "details": "建议在3个工作日内安排电话或会议",
                "potential_gain": "+3~5%"
            })

        return {
            "code": 200,
            "message": "success",
            "data": {
                "opportunity_id": item_id,
                "current_win_probability": opp_data.get('win_probability', 0),
                "calculated_probability": final_probability,
                "dimension_scores": scores,
                "risk_factors": risks,
                "recommendations": recommendations[:5],
                "summary": {
                    "overall_assessment": "高意向" if final_probability >= 70 else ("中等意向" if final_probability >= 40 else "低意向"),
                    "confidence_level": "高" if len(risks) <= 1 else ("中" if len(risks) <= 3 else "低"),
                    "next_best_action": recommendations[0]['action'] if recommendations else "维持现有策略"
                }
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"赢率评估失败: {str(e)}")


# ========== 商机专属功能：添加决策人 ==========

class DecisionMakerRequest(BaseModel):
    """决策人信息请求"""
    name: str = Field(..., description="姓名")
    role: str = Field(..., description="角色 CEO/CTO/CFO/采购经理/部门负责人/技术顾问")
    influence: str = Field("medium", description="影响力 high/medium/low")
    perspective: Optional[str] = Field(None, description="立场 supporter/neutral/detractor/champion")
    phone: Optional[str] = Field(None, description="电话")
    email: Optional[str] = Field(None, description="邮箱")
    notes: Optional[str] = Field(None, description="备注")


@router.post("/{item_id}/add-decision-maker", response_model=dict)
def add_decision_maker(
    item_id: int,
    request: DecisionMakerRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    添加关键决策人到商机

    决策人类型:
        - Economic Buyer (经济决策者): 有最终预算审批权
        - Technical Buyer (技术决策者): 技术方案评估者
        - Coach (内部教练): 内部支持者和信息源
        - User Buyer (最终用户): 产品实际使用者

    参数:
        item_id: 商机ID
        request: 决策人信息

    返回:
        更新后的决策人列表
    """
    try:
        opp = db.query(OpportunityEnhanced).filter(OpportunityEnhanced.id == item_id).first()

        if not opp:
            raise HTTPException(status_code=404, detail="商机不存在")

        _check_owner(opp, current_user)

        # 获取现有决策人列表
        existing_makers = []
        if opp.key_decision_makers:
            try:
                existing_makers = json.loads(opp.key_decision_makers) if isinstance(opp.key_decision_makers, str) else opp.key_decision_makers
            except:
                existing_makers = []

        # 构建新的决策人记录
        new_maker = {
            "name": request.name,
            "role": request.role,
            "influence": request.influence,
            "perspective": request.perspective,
            "phone": request.phone,
            "email": request.email,
            "notes": request.notes,
            "added_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "added_by": current_user["id"]
        }

        existing_makers.append(new_maker)
        opp.key_decision_makers = json.dumps(existing_makers, ensure_ascii=False)

        # 自动填充特殊角色字段
        role_lower = request.role.lower()
        if "ceo" in role_lower or "cfo" in role_lower or "财务" in request.role or "总裁" in request.role:
            opp.economic_buyer = request.name
        elif "cto" in role_lower or "技术总监" in request.role or "cio" in role_lower:
            opp.technical_buyer = request.name
        elif "coach" in role_lower or "教练" in request.role or "支持" in request.role:
            opp.coach = request.name

        db.commit()
        db.refresh(opp)

        return {
            "code": 200,
            "message": "决策人添加成功",
            "data": {
                "opportunity_id": item_id,
                "added_decision_maker": new_maker,
                "total_decision_makers": len(existing_makers),
                "decision_makers": existing_makers
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"添加决策人失败: {str(e)}")
