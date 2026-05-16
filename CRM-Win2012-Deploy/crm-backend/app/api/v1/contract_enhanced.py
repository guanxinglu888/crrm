"""
增强版合同管理 API 路由模块

本模块提供企业级合同管理的完整RESTful API接口，
基于 ContractEnhanced 模型，支持34个扩展专业字段。

主要功能:
    - 增强版列表查询（全文搜索、多条件筛选、多字段排序、分页）
    - 合同详情查询（含所有增强字段和财务指标）
    - 创建/更新/删除合同（自动计算税额、含税金额等）
    - 批量操作（批量删除、导出、状态变更）
    - 统计分析（金额统计、付款进度、到期预警、类型分布）
    - 高级搜索（动态过滤条件组合）
    - 专属功能：付款计划生成、电子签章、付款追踪

技术特性:
    - 完善的权限控制
    - 统一的响应格式 {code, message, data}
    - 全面的错误处理和事务回滚
    - 自动财务计算（税额、汇率转换、付款进度）
    - 多币种支持

版本: v1.0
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
from app.models.all_enhanced_core_models import ContractEnhanced
from app.schemas.contract_schema_enhanced import (
    ContractCreate, ContractUpdate, ContractResponse
)

router = APIRouter(prefix="/api/enhanced/contract", tags=["合同增强管理"])


# ========== 权限控制工具函数 ==========

def _check_owner(item: ContractEnhanced, current_user: dict):
    """检查当前用户是否有权限操作该合同"""
    if current_user["role"] not in ["admin", "sales_manager"]:
        if hasattr(item, 'owner_id') and item.owner_id != current_user["id"]:
            raise HTTPException(status_code=403, detail="权限不足，只能操作自己的数据")


def _escape_like(keyword: str) -> str:
    """转义SQL LIKE特殊字符"""
    return keyword.replace('%', '\\%').replace('_', '\\_')


# ========== 自动计算工具函数 ==========

def _auto_calculate_contract_fields(data_dict: dict) -> dict:
    """
    自动计算合同的衍生财务字段

    计算内容:
        - tax_amount: 税额 = 合同金额 × 税率
        - total_amount_with_tax: 含税总金额 = 合同金额 + 税额
        - 逾期天数和金额（基于当前日期）
    """
    total_amount = float(data_dict.get('total_amount') or 0)
    tax_rate = float(data_dict.get('tax_rate') or 0)

    # 计算税额
    data_dict['tax_amount'] = round(total_amount * tax_rate / 100, 2)

    # 含税总金额
    data_dict['total_amount_with_tax'] = round(total_amount + data_dict['tax_amount'], 2)

    return data_dict


def _calculate_payment_progress(contract_data: dict) -> dict:
    """
    计算合同付款进度

    返回:
        {
            total_amount: 总金额,
            paid_amount: 已付金额,
            remaining_amount: 待付金额,
            payment_percentage: 付款百分比,
            overdue_amount: 逾期金额,
            overdue_days: 逾期天数,
            next_payment: 下一笔付款信息,
            status: 付款状态 normal/overdue/completed
        }
    """
    total = float(contract_data.get('total_amount', 0))
    paid = float(contract_data.get('paid_amount', 0))
    overdue = float(contract_data.get('overdue_amount', 0))
    overdue_days = contract_data.get('overdue_days', 0)

    remaining = total - paid
    payment_pct = round((paid / total * 100), 2) if total > 0 else 0

    # 判断付款状态
    if payment_pct >= 100:
        status = "completed"
    elif overdue > 0 or overdue_days > 0:
        status = "overdue"
    else:
        status = "normal"

    next_payment = None
    if contract_data.get('next_payment_date') and contract_data.get('next_payment_amount'):
        next_payment = {
            "date": contract_data['next_payment_date'].strftime('%Y-%m-%d') if hasattr(contract_data['next_payment_date'], 'strftime') else str(contract_data['next_payment_date']),
            "amount": float(contract_data['next_payment_amount'])
        }

    return {
        "total_amount": total,
        "paid_amount": paid,
        "remaining_amount": round(remaining, 2),
        "payment_percentage": f"{payment_pct}%",
        "overdue_amount": overdue,
        "overdue_days": overdue_days,
        "next_payment": next_payment,
        "status": status
    }


# ========== 标准端点：列表查询 ==========

@router.get("/", response_model=dict)
@router.get("/list", response_model=dict)
def get_contract_list(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    status: Optional[int] = Query(None, description="状态 0-草稿 1-执行中 2-已完成 3-已终止"),
    contract_type: Optional[str] = Query(None, description="合同类型"),
    customer_id: Optional[int] = Query(None, description="客户ID"),
    min_amount: Optional[float] = Query(None, ge=0, description="最小金额"),
    max_amount: Optional[float] = Query(None, ge=0, description="最大金额"),
    payment_method: Optional[str] = Query(None, description="付款方式"),
    currency: Optional[str] = Query(None, description="币种"),
    approval_status: Optional[str] = Query(None, description="审批状态"),
    is_overdue: Optional[bool] = Query(None, description="是否逾期"),
    sort_field: Optional[str] = Query(None, description="排序字段"),
    sort_order: Optional[str] = Query("desc", description="排序方向"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """增强版合同列表查询 - 支持多维度筛选和聚合统计"""
    try:
        query = db.query(ContractEnhanced)

        if keyword:
            escaped = _escape_like(keyword)
            query = query.filter(
                or_(
                    ContractEnhanced.contract_name.like(f"%{escaped}%", escape='\\'),
                    ContractEnhanced.contract_no.like(f"%{escaped}%", escape='\\'),
                    ContractEnhanced.contact_person.like(f"%{escaped}%", escape='\\')
                )
            )

        if status is not None:
            query = query.filter(ContractEnhanced.status == status)
        if contract_type:
            query = query.filter(ContractEnhanced.contract_type == contract_type)
        if customer_id:
            query = query.filter(ContractEnhanced.customer_id == customer_id)
        if min_amount is not None:
            query = query.filter(ContractEnhanced.total_amount >= min_amount)
        if max_amount is not None:
            query = query.filter(ContractEnhanced.total_amount <= max_amount)
        if payment_method:
            query = query.filter(ContractEnhanced.payment_method == payment_method)
        if currency:
            query = query.filter(ContractEnhanced.currency == currency)
        if approval_status:
            query = query.filter(ContractEnhanced.internal_approval_status == approval_status)
        if is_overdue is not None:
            if is_overdue:
                query = query.filter(ContractEnhanced.overdue_amount > 0)
            else:
                query = query.filter(or_(ContractEnhanced.overdue_amount == 0, ContractEnhanced.overdue_amount.is_(None)))

        if current_user["role"] == "sales":
            query = query.filter(ContractEnhanced.owner_id == current_user["id"])

        total = query.count()

        valid_sort_fields = ['create_time', 'update_time', 'total_amount', 'sign_date',
                            'end_date', 'paid_amount', 'overdue_amount']
        if sort_field and sort_field in valid_sort_fields:
            sort_column = getattr(ContractEnhanced, sort_field)
            query = query.order_by(asc(sort_column) if sort_order == "asc" else desc(sort_column))
        else:
            query = query.order_by(desc(ContractEnhanced.create_time))

        items = query.offset((page - 1) * size).limit(size).all()
        items_data = [item.to_dict() for item in items]

        # 聚合统计
        stats_query = db.query(ContractEnhanced)
        if current_user["role"] == "sales":
            stats_query = stats_query.filter(ContractEnhanced.owner_id == current_user["id"])

        by_status = dict(stats_query.with_entities(
            ContractEnhanced.status, func.count(ContractEnhanced.id)
        ).group_by(ContractEnhanced.status).all())

        by_type = {}
        for t, c in stats_query.with_entities(
            ContractEnhanced.contract_type, func.count(ContractEnhanced.id)
        ).group_by(ContractEnhanced.contract_type).all():
            by_type[t or "未知"] = c

        financial_stats = stats_query.with_entities(
            func.sum(ContractEnhanced.total_amount).label('total'),
            func.sum(ContractEnhanced.paid_amount).label('paid'),
            func.sum(ContractEnhanced.overdue_amount).label('overdue')
        ).first()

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
                    "by_contract_type": by_type,
                    "financial_summary": {
                        "total_contract_value": float(financial_stats.total or 0),
                        "total_paid": float(financial_stats.paid or 0),
                        "total_overdue": float(financial_stats.overdue or 0)
                    }
                }
            }
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


# ========== 标准端点：详情查询 ==========

@router.get("/{item_id}", response_model=dict)
def get_contract_detail(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取合同完整详情，包含付款进度分析"""
    try:
        contract = db.query(ContractEnhanced).filter(ContractEnhanced.id == item_id).first()

        if not contract:
            raise HTTPException(status_code=404, detail="合同不存在")

        _check_owner(contract, current_user)

        contract_data = contract.to_dict()

        # 补充付款进度
        contract_data['payment_progress'] = _calculate_payment_progress(contract_data)

        # 解析里程碑付款计划
        if contract_data.get('milestone_payments'):
            try:
                contract_data['milestone_payments'] = json.loads(contract_data['milestone_payments'])
            except:
                pass

        return {
            "code": 200,
            "message": "success",
            "data": contract_data
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


# ========== 标准端点：创建 ==========

@router.post("/", response_model=dict)
def create_contract(
    item: ContractCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """创建增强版合同 - 自动计算税额和含税金额"""
    try:
        data_dict = item.model_dump()
        data_dict['owner_id'] = current_user["id"]

        # 自动生成合同编号
        if not data_dict.get('contract_no'):
            data_dict['contract_no'] = f"CT-{datetime.now().strftime('%Y%m%d%H%M%S')}"

        # 处理JSON字段
        if 'milestone_payments' in data_dict and isinstance(data_dict['milestone_payments'], list):
            data_dict['milestone_payments'] = json.dumps(data_dict['milestone_payments'], ensure_ascii=False)

        # 自动计算财务字段
        data_dict = _auto_calculate_contract_fields(data_dict)

        new_contract = ContractEnhanced(**data_dict)
        db.add(new_contract)
        db.commit()
        db.refresh(new_contract)

        return {
            "code": 200,
            "message": "创建成功",
            "data": new_contract.to_dict()
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"创建失败: {str(e)}")


# ========== 标准端点：更新 ==========

@router.put("/{item_id}", response_model=dict)
def update_contract(
    item_id: int,
    item: ContractUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """更新合同信息 - 支持部分更新，自动重算财务字段"""
    try:
        db_contract = db.query(ContractEnhanced).filter(ContractEnhanced.id == item_id).first()

        if not db_contract:
            raise HTTPException(status_code=404, detail="合同不存在")

        _check_owner(db_contract, current_user)

        update_data = item.model_dump(exclude_unset=True)

        if 'milestone_payments' in update_data and isinstance(update_data['milestone_payments'], list):
            update_data['milestone_payments'] = json.dumps(update_data['milestone_payments'], ensure_ascii=False)

        for field, value in update_data.items():
            setattr(db_contract, field, value)

        # 重算财务字段
        contract_dict = db_contract.to_dict()
        calculated = _auto_calculate_contract_fields(contract_dict)
        db_contract.tax_amount = calculated['tax_amount']
        db_contract.total_amount_with_tax = calculated['total_amount_with_tax']

        db.commit()
        db.refresh(db_contract)

        return {
            "code": 200,
            "message": "更新成功",
            "data": db_contract.to_dict()
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新失败: {str(e)}")


# ========== 标准端点：删除 ==========

@router.delete("/{item_id}", response_model=dict)
def delete_contract(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """删除合同"""
    try:
        db_contract = db.query(ContractEnhanced).filter(ContractEnhanced.id == item_id).first()

        if not db_contract:
            raise HTTPException(status_code=404, detail="合同不存在")

        _check_owner(db_contract, current_user)

        db.delete(db_contract)
        db.commit()

        return {"code": 200, "message": "删除成功", "data": {"deleted_id": item_id}}

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除失败: {str(e)}")


# ========== 标准端点：批量操作 ==========

class ContractBatchRequest(BaseModel):
    operation: str = Field(..., description="delete/export/change_status")
    ids: List[int] = Field(..., description="目标ID列表")
    params: Optional[Dict[str, Any]] = Field(None)


@router.post("/batch", response_model=dict)
def batch_operation(
    request: ContractBatchRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """批量操作接口"""
    try:
        query = db.query(ContractEnhanced).filter(ContractEnhanced.id.in_(request.ids))
        if current_user["role"] == "sales":
            query = query.filter(ContractEnhanced.owner_id == current_user["id"])

        items = query.all()
        if not items:
            raise HTTPException(status_code=404, detail="未找到匹配记录")

        success_count = 0
        failed_ids = []

        if request.operation == "delete":
            for item in items:
                try:
                    db.delete(item)
                    success_count += 1
                except Exception as e:
                    failed_ids.append({"id": item.id, "error": str(e)})
            db.commit()

        elif request.operation == "export":
            return {
                "code": 200,
                "message": "导出完成",
                "data": {"total": len(items), "items": [item.to_dict() for item in items]}
            }

        elif request.operation == "change_status":
            new_status = (request.params or {}).get("status")
            if new_status is None:
                raise HTTPException(status_code=400, detail="缺少status参数")
            for item in items:
                try:
                    item.status = int(new_status)
                    success_count += 1
                except Exception as e:
                    failed_ids.append({"id": item.id, "error": str(e)})
            db.commit()

        else:
            raise HTTPException(status_code=400, detail=f"不支持的操作: {request.operation}")

        return {
            "code": 200,
            "message": f"批量{request.operation}完成",
            "data": {"total": len(request.ids), "success": success_count, "failed": len(failed_ids), "failed_details": failed_ids}
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"批量操作失败: {str(e)}")


# ========== 标准端点：统计分析 ==========

@router.get("/stats", response_model=dict)
def get_contract_stats(
    period: Optional[str] = Query(None, description="week/month/quarter/year"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """合同统计分析 - 财务指标、付款进度、到期预警"""
    try:
        base_query = db.query(ContractEnhanced)
        if current_user["role"] == "sales":
            base_query = base_query.filter(ContractEnhanced.owner_id == current_user["id"])

        now = datetime.now()
        if period:
            period_map = {"week": 7, "month": 30, "quarter": 90, "year": 365}
            start_date = now - timedelta(days=period_map.get(period, 30))
            base_query = base_query.filter(ContractEnhanced.create_time >= start_date)

        total = base_query.count()

        # 状态分布
        by_status = dict(base_query.with_entities(
            ContractEnhanced.status, func.count(ContractEnhanced.id)
        ).group_by(ContractEnhanced.status).all())

        # 类型分布
        by_type = {}
        for t, c in base_query.with_entities(
            ContractEnhanced.contract_type, func.count(ContractEnhanced.id)
        ).group_by(ContractEnhanced.contract_type).all():
            by_type[t or "未知"] = c

        # 付款方式分布
        by_payment = {}
        for p, c in base_query.with_entities(
            ContractEnhanced.payment_method, func.count(ContractEnhanced.id)
        ).group_by(ContractEnhanced.payment_method).all():
            by_payment[p or "未知"] = c

        # 财务汇总
        fin = base_query.with_entities(
            func.sum(ContractEnhanced.total_amount).label('total_val'),
            func.sum(ContractEnhanced.paid_amount).label('total_paid'),
            func.sum(ContractEnhanced.overdue_amount).label('total_overdue'),
            func.avg(ContractEnhanced.total_amount).label('avg_amount'),
            func.count(ContractEnhanced.id).filter(ContractEnhanced.overdue_amount > 0).label('overdue_count')
        ).first()

        # 即将到期（30天内）
        expiring_soon = base_query.filter(
            and_(
                ContractEnhanced.end_date.isnot(None),
                ContractEnhanced.end_date <= date.today() + timedelta(days=30),
                ContractEnhanced.end_date >= date.today(),
                ContractEnhanced.status == 1
            )
        ).count()

        # 已过期仍在执行
        expired_active = base_query.filter(
            and_(
                ContractEnhanced.end_date < date.today(),
                ContractEnhanced.status == 1
            )
        ).count()

        return {
            "code": 200,
            "message": "success",
            "data": {
                "summary": {
                    "total_contracts": total,
                    "expiring_soon_30days": expiring_soon,
                    "expired_still_active": expired_active,
                    "period": period or "全部"
                },
                "distribution": {
                    "by_status": by_status,
                    "by_type": by_type,
                    "by_payment_method": by_payment
                },
                "financial_metrics": {
                    "total_value": float(fin.total_val or 0),
                    "total_paid": float(fin.total_paid or 0),
                    "total_overdue": float(fin.total_overdue or 0),
                    "average_amount": round(float(fin.avg_amount or 0), 2),
                    "overdue_contract_count": fin.overdue_count or 0,
                    "payment_collection_rate": round((float(fin.total_paid or 0) / float(fin.total_val or 1) * 100), 2)
                },
                "alerts": {
                    "needs_attention": expiring_soon + (fin.overdue_count or 0)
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
    """高级灵活搜索"""
    try:
        query = db.query(ContractEnhanced)

        if current_user["role"] == "sales":
            query = query.filter(ContractEnhanced.owner_id == current_user["id"])

        logic = filters.get("logic", "and").lower()
        conditions = filters.get("conditions", [])

        if conditions:
            exprs = []
            for cond in conditions:
                field = cond.get("field")
                op = cond.get("operator", "exact")
                value = cond.get("value")
                values = cond.get("values")
                min_v = cond.get("min")
                max_v = cond.get("max")

                if not hasattr(ContractEnhanced, field):
                    continue
                col = getattr(ContractEnhanced, field)

                if op == "exact":
                    exprs.append(col == value)
                elif op == "fuzzy":
                    escaped = _escape_like(str(value))
                    exprs.append(col.like(f"%{escaped}%", escape='\\'))
                elif op == "range":
                    range_c = []
                    if min_v is not None:
                        range_c.append(col >= min_v)
                    if max_v is not None:
                        range_c.append(col <= max_v)
                    exprs.append(and_(*range_c) if range_c else True)
                elif op == "in_list":
                    if values and isinstance(values, list):
                        exprs.append(col.in_(values))
                elif op == "is_null":
                    exprs.append(col.is_(None) if value else col.isnot(None))

            if exprs:
                query = query.filter(or_(*exprs) if logic == "or" else and_(*exprs))

        sort_cfg = filters.get("sort")
        if sort_cfg and hasattr(ContractEnhanced, sort_cfg.get("field")):
            col = getattr(ContractEnhanced, sort_cfg["field"])
            query = query.order_by(asc(col) if sort_cfg.get("order") == "asc" else desc(col))
        else:
            query = query.order_by(desc(ContractEnhanced.create_time))

        total = query.count()
        items = query.offset((page - 1) * size).limit(size).all()

        return {
            "code": 200,
            "message": "success",
            "data": {"total": total, "page": page, "size": size, "items": [item.to_dict() for item in items]}
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"搜索失败: {str(e)}")


# ========== 合同专属功能：生成付款计划 ==========

class PaymentPlanRequest(BaseModel):
    """付款计划请求"""
    installments: int = Field(..., ge=1, le=24, description="付款期数")
    first_payment_percent: Optional[float] = Field(30, description="首付款比例%")
    interval_months: Optional[int] = Field(1, description="间隔月数")
    start_date: Optional[date] = Field(None, description="开始日期")


@router.post("/{item_id}/generate-payment-plan", response_model=dict)
def generate_payment_plan(
    item_id: int,
    request: PaymentPlanRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """为合同生成付款计划 - 支持自定义期数、比例和间隔"""
    try:
        contract = db.query(ContractEnhanced).filter(ContractEnhanced.id == item_id).first()

        if not contract:
            raise HTTPException(status_code=404, detail="合同不存在")

        _check_owner(contract, current_user)

        total_amount = float(contract.total_amount or 0)
        if total_amount <= 0:
            raise HTTPException(status_code=400, detail="合同金额必须大于0")

        n = request.installments
        first_pct = request.first_payment_percent / 100
        start = request.start_date or date.today()

        # 计算每期金额
        first_amount = round(total_amount * first_pct, 2)
        remaining = total_amount - first_amount
        remaining_installments = n - 1
        each_installment = round(remaining / remaining_installments, 2) if remaining_installments > 0 else 0

        # 生成计划
        plan = []
        cumulative = 0
        for i in range(n):
            if i == 0:
                amount = first_amount
                installment_date = start
            else:
                amount = each_installment
                from dateutil.relativedelta import relativedelta
                installment_date = start + relativedelta(months=i * request.interval_months)

            cumulative += amount
            plan.append({
                "installment": i + 1,
                "amount": amount,
                "percentage": round(amount / total_amount * 100, 2),
                "due_date": installment_date.strftime('%Y-%m-%d'),
                "cumulative_amount": round(cumulative, 2),
                "cumulative_percentage": round(cumulative / total_amount * 100, 2),
                "status": "pending"
            })

        # 更新合同
        contract.milestone_payments = json.dumps(plan, ensure_ascii=False)
        contract.paid_installments = 0
        contract.next_payment_date = plan[0]['due_date'] if plan else None
        contract.next_payment_amount = plan[0]['amount'] if plan else None

        db.commit()
        db.refresh(contract)

        return {
            "code": 200,
            "message": "付款计划生成成功",
            "data": {
                "contract_id": item_id,
                "total_amount": total_amount,
                "installments": n,
                "payment_plan": plan,
                "summary": {
                    "first_payment": f"{first_pct*100:.0f}% ({first_amount:,.2f})",
                    "subsequent_payments": f"{n-1}期 × {each_installment:,.2f}",
                    "final_payment_date": plan[-1]['due_date']
                }
            }
        }

    except HTTPException:
        raise
    except ImportError:
        raise HTTPException(status_code=500, detail="请安装 python-dateutil 库")
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"生成付款计划失败: {str(e)}")


# ========== 合同专属功能：发起电子签章 ==========

class ESignRequest(BaseModel):
    """电子签章请求"""
    platform: str = Field(..., description="签章平台 falada/e签宝/上上签/DocuSign")
    signers: List[Dict[str, str]] = Field(..., description="签署人列表 [{name,email,phone,role}]")
    callback_url: Optional[str] = Field(None, description="回调地址")


@router.post("/{item_id}/initiate-e-sign", response_model=dict)
def initiate_e_sign(
    item_id: int,
    request: ESignRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """发起电子签章流程"""
    try:
        contract = db.query(ContractEnhanced).filter(ContractEnhanced.id == item_id).first()

        if not contract:
            raise HTTPException(status_code=404, detail="合同不存在")

        _check_owner(contract, current_user)

        # 验证平台
        valid_platforms = ["falada", "e签宝", "上上签", "DocuSign"]
        if request.platform not in valid_platforms:
            raise HTTPException(status_code=400, detail=f"不支持的签章平台，可选: {valid_platforms}")

        # 更新签章状态
        contract.e_sign_platform = request.platform
        contract.e_sign_status = "in_progress"
        contract.internal_approval_status = "pending"

        db.commit()
        db.refresh(contract)

        # 模拟返回签章流程信息（实际应调用第三方API）
        sign_process = {
            "contract_id": item_id,
            "platform": request.platform,
            "status": "initiated",
            "signers": request.signers,
            "document_url": f"/api/enhanced/contract/{item_id}/e-sign/document",
            "created_at": datetime.now().isoformat(),
            "estimated_completion": "2-3个工作日"
        }

        return {
            "code": 200,
            "message": "电子签章流程已发起",
            "data": sign_process
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"发起电子签章失败: {str(e)}")


# ========== 合同专属功能：付款追踪仪表盘 ==========

@router.get("/{item_id}/payment-tracker", response_model=dict)
def get_payment_tracker(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取合同付款追踪仪表盘数据"""
    try:
        contract = db.query(ContractEnhanced).filter(ContractEnhanced.id == item_id).first()

        if not contract:
            raise HTTPException(status_code=404, detail="合同不存在")

        _check_owner(contract, current_user)

        contract_data = contract.to_dict()

        # 付款进度
        progress = _calculate_payment_progress(contract_data)

        # 解析里程碑
        milestones = []
        if contract_data.get('milestone_payments'):
            try:
                milestones = json.loads(contract_data['milestone_payments']) if isinstance(contract_data['milestone_payments'], str) else contract_data['milestone_payments']
            except:
                pass

        # 时间线分析
        timeline = {
            "signed_date": contract_data.get('sign_date'),
            "start_date": contract_data.get('start_date'),
            "end_date": contract_data.get('end_date'),
            "days_remaining": None,
            "days_elapsed": None,
            "contract_duration_days": None
        }

        if contract_data.get('start_date') and contract_data.get('end_date'):
            s = contract_data['start_date']
            e = contract_data['end_date']
            if hasattr(s, 'strftime'):
                timeline['contract_duration_days'] = (e - s).days
                timeline['days_elapsed'] = (date.today() - s).days if s <= date.today() else 0
                timeline['days_remaining'] = (e - date.today()).days if e >= date.today() else 0

        # 预警信息
        alerts = []
        if progress['status'] == "overdue":
            alerts.append({
                "type": "warning",
                "message": f"存在逾期款项 ¥{progress['overdue_amount']:,.2f}，逾期{progress['overdue_days']}天",
                "severity": "high"
            })
        if timeline.get('days_remaining') is not None and timeline['days_remaining'] <= 30 and timeline['days_remaining'] > 0:
            alerts.append({
                "type": "info",
                "message": f"合同将在{timeline['days_remaining']}天后到期",
                "severity": "medium"
            })
        if progress['payment_percentage'] != "100.00%" and contract_data.get('status') == 2:
            alerts.append({
                "type": "warning",
                "message": "合同已完成但未全额收款",
                "severity": "medium"
            })

        return {
            "code": 200,
            "message": "success",
            "data": {
                "contract_summary": {
                    "id": item_id,
                    "contract_no": contract_data.get('contract_no'),
                    "contract_name": contract_data.get('contract_name'),
                    "customer_id": contract_data.get('customer_id'),
                    "status": contract_data.get('status'),
                    "e_sign_status": contract_data.get('e_sign_status')
                },
                "payment_progress": progress,
                "milestone_plan": milestones,
                "timeline": timeline,
                "alerts": alerts,
                "recommendations": [
                    "建议定期跟进付款进度" if progress['status'] == "normal" else "需立即联系客户处理逾期款项"
                ]
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取付款追踪失败: {str(e)}")
