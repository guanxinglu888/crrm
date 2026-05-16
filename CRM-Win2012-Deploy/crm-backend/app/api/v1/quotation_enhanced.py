"""
增强版报价管理 API 路由模块

基于 QuotationEnhanced 模型，支持30个扩展专业字段。
提供版本管理、利润分析、审批流程等功能。

版本: v1.0
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Body
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, func, desc, asc
from typing import Optional, List, Dict, Any
from datetime import datetime, date, timedelta
from pydantic import BaseModel, Field
import json

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.all_enhanced_core_models import QuotationEnhanced
from app.schemas.quotation_schema_enhanced import (
    QuotationCreate, QuotationUpdate, QuotationResponse
)

router = APIRouter(prefix="/api/enhanced/quotation", tags=["报价增强管理"])


def _check_owner(item: QuotationEnhanced, current_user: dict):
    if current_user["role"] not in ["admin", "sales_manager"]:
        if hasattr(item, 'owner_id') and item.owner_id != current_user["id"]:
            raise HTTPException(status_code=403, detail="权限不足")


def _escape_like(kw):
    return kw.replace('%', '\\%').replace('_', '\\_')


# ========== 列表查询 ==========

@router.get("/", response_model=dict)
@router.get("/list", response_model=dict)
def get_list(
    page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100),
    keyword: Optional[str] = None,
    customer_id: Optional[int] = None,
    opportunity_id: Optional[int] = None,
    quotation_status: Optional[str] = None,
    currency: Optional[str] = None,
    min_amount: Optional[float] = Query(None, ge=0),
    max_amount: Optional[float] = Query(None, ge=0),
    min_margin: Optional[float] = Query(None),
    max_margin: Optional[float] = Query(None),
    approval_status: Optional[str] = None,
    version: Optional[int] = None,
    sort_field: Optional[str] = None, sort_order: str = "desc",
    db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)
):
    """增强版报价列表查询 - 支持金额、利润率、状态等多维筛选"""
    try:
        q = db.query(QuotationEnhanced)
        if keyword:
            e = _escape_like(keyword)
            q = q.filter(or_(
                QuotationEnhanced.internal_notes.like(f"%{e}%", escape='\\'),
                QuotationEnhanced.customization_details.like(f"%{e}%", escape='\\')
            ))
        if customer_id: q = q.filter(QuotationEnhanced.customer_id == customer_id)
        if opportunity_id: q = q.filter(QuotationEnhanced.opportunity_id == opportunity_id)
        if quotation_status: q = q.filter(QuotationEnhanced.quotation_status == quotation_status)
        if currency: q = q.filter(QuotationEnhanced.currency == currency)
        if min_amount is not None: q = q.filter(QuotationEnhanced.grand_total >= min_amount)
        if max_amount is not None: q = q.filter(QuotationEnhanced.grand_total <= max_amount)
        if min_margin is not None: q = q.filter(QuotationEnhanced.profit_margin_percent >= min_margin)
        if max_margin is not None: q = q.filter(QuotationEnhanced.profit_margin_percent <= max_margin)
        if approval_status: q = q.filter(QuotationEnhanced.approval_status == approval_status)
        if version is not None: q = q.filter(QuotationEnhanced.quotation_version == version)

        if current_user["role"] == "sales":
            q = q.filter(QuotationEnhanced.owner_id == current_user["id"])

        total = q.count()
        valid_sorts = ['create_time', 'update_time', 'grand_total', 'profit_margin_percent',
                       'quotation_version', 'view_count', 'last_viewed_time']
        if sort_field in valid_sorts:
            c = getattr(QuotationEnhanced, sort_field)
            q = q.order_by(asc(c) if sort_order == "asc" else desc(c))
        else:
            q = q.order_by(desc(QuotationEnhanced.create_time))

        items = q.offset((page-1)*size).limit(size).all()

        # 聚合统计
        sq = db.query(QuotationEnhanced)
        if current_user["role"] == "sales":
            sq = sq.filter(QuotationEnhanced.owner_id == current_user["id"])

        by_status = {}
        for s, c in sq.with_entities(QuotationEnhanced.quotation_status, func.count(QuotationEnhanced.id)).group_by(QuotationEnhanced.quotation_status).all():
            by_status[s or "未知"] = c

        by_approval = {}
        for s, c in sq.with_entities(QuotationEnhanced.approval_status, func.count(QuotationEnhanced.id)).group_by(QuotationEnhanced.approval_status).all():
            by_approval[s or "无需审批"] = c

        fin = sq.with_entities(
            func.sum(QuotationEnhanced.grand_total).label('total'),
            func.sum(QuotationEnhanced.gross_profit).label('profit'),
            func.avg(QuotationEnhanced.profit_margin_percent).label('avg_margin'),
            func.count(QuotationEnhanced.id).filter(QuotationEnhanced.margin_warning == True).label('warning_count')
        ).first()

        return {
            "code": 200, "message": "success",
            "data": {
                "total": total, "page": page, "size": size,
                "items": [i.to_dict() for i in items],
                "stats": {
                    "by_status": by_status,
                    "by_approval_status": by_approval,
                    "financial_summary": {
                        "total_quotation_value": float(fin.total or 0),
                        "total_gross_profit": float(fin.profit or 0),
                        "average_margin_percent": round(float(fin.avg_margin or 0), 2),
                        "low_margin_warning_count": fin.warning_count or 0
                    }
                }
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== 详情 ==========

@router.get("/{item_id}", response_model=dict)
def get_detail(item_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """获取报价详情，包含成本分解和审批历史"""
    try:
        item = db.query(QuotationEnhanced).filter(QuotationEnhanced.id == item_id).first()
        if not item:
            raise HTTPException(status_code=404, detail="不存在")
        _check_owner(item, current_user)
        d = item.to_dict()
        for f in ['cost_breakdown', 'competitor_comparison', 'approval_history']:
            if d.get(f):
                try: d[f] = json.loads(d[f]) if isinstance(d[f], str) else d[f]
                except: pass
        return {"code": 200, "message": "success", "data": d}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== 创建 ==========

@router.post("/", response_model=dict)
def create_item(item: QuotationCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """创建报价（自动设为版本1）"""
    try:
        d = item.model_dump()
        d['owner_id'] = current_user["id"]
        d['quotation_version'] = 1
        for jf in ['cost_breakdown', 'competitor_comparison']:
            if jf in d and isinstance(d[jf], list):
                d[jf] = json.dumps(d[jf], ensure_ascii=False)

        # 自动计算利润相关字段
        grand_total = float(d.get('grand_total') or 0)
        total_cost = float(d.get('total_cost') or 0)
        d['gross_profit'] = round(grand_total - total_cost, 2)
        d['profit_margin_percent'] = round((d['gross_profit'] / grand_total * 100), 2) if grand_total > 0 else 0
        d['margin_warning'] = d['profit_margin_percent'] < 20  # 利润率低于20%预警

        new_item = QuotationEnhanced(**d)
        db.add(new_item); db.commit(); db.refresh(new_item)
        return {"code": 200, "message": "创建成功", "data": new_item.to_dict()}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ========== 更新 ==========

@router.put("/{item_id}", response_model=dict)
def update_item(item_id: int, item: QuotationUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    try:
        db_item = db.query(QuotationEnhanced).filter(QuotationEnhanced.id == item_id).first()
        if not db_item:
            raise HTTPException(status_code=404, detail="不存在")
        _check_owner(db_item, current_user)
        ud = item.model_dump(exclude_unset=True)
        for jf in ['cost_breakdown', 'competitor_comparison', 'approval_history']:
            if jf in ud and isinstance(ud[jf], list):
                ud[jf] = json.dumps(ud[jf], ensure_ascii=False)
        for k, v in ud.items():
            setattr(db_item, k, v)

        # 重算利润
        gt = float(db_item.grand_total or 0)
        tc = float(db_item.total_cost or 0)
        db_item.gross_profit = round(gt - tc, 2)
        db_item.profit_margin_percent = round((db_item.gross_profit / gt * 100), 2) if gt > 0 else 0
        db_item.margin_warning = db_item.profit_margin_percent < 20

        db.commit(); db.refresh(db_item)
        return {"code": 200, "message": "更新成功", "data": db_item.to_dict()}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ========== 删除 ==========

@router.delete("/{item_id}", response_model=dict)
def delete_item(item_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    try:
        item = db.query(QuotationEnhanced).filter(QuotationEnhanced.id == item_id).first()
        if not item:
            raise HTTPException(status_code=404, detail="不存在")
        _check_owner(item, current_user)
        db.delete(item); db.commit()
        return {"code": 200, "message": "删除成功", "data": {"deleted_id": item_id}}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ========== 批量操作 ==========

class BatchReq(BaseModel):
    operation: str; ids: List[int]; params: Optional[Dict] = None


@router.post("/batch", response_model=dict)
def batch_op(req: BatchReq, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    try:
        q = db.query(QuotationEnhanced).filter(QuotationEnhanced.id.in_(req.ids))
        if current_user["role"] == "sales":
            q = q.filter(QuotationEnhanced.owner_id == current_user["id"])
        items = q.all()
        if not items:
            raise HTTPException(status_code=404, detail="无匹配记录")
        ok, fail = 0, []
        if req.operation == "delete":
            for i in items:
                try: db.delete(i); ok += 1
                except Exception as e: fail.append({"id": i.id, "error": str(e)})
            db.commit()
        elif req.operation == "export":
            return {"code": 200, "message": "导出完成", "data": {"total": len(items), "items": [i.to_dict() for i in items]}}
        elif req.operation == "change_status":
            status = (req.params or {}).get("status")
            if not status:
                raise HTTPException(status_code=400, detail="缺少status参数")
            for i in items:
                try: i.quotation_status = status; ok += 1
                except Exception as e: fail.append({"id": i.id, "error": str(e)})
            db.commit()
        else:
            raise HTTPException(status_code=400, detail=f"不支持: {req.operation}")
        return {"code": 200, "message": f"批量{req.operation}完成", "data": {"total": len(req.ids), "success": ok, "failed": len(fail), "details": fail}}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ========== 统计分析 ==========

@router.get("/stats", response_model=dict)
def get_stats(period: Optional[str] = None, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """报价统计分析 - 利润、转化率、版本分析"""
    try:
        base = db.query(QuotationEnhanced)
        if current_user["role"] == "sales":
            base = base.filter(QuotationEnhanced.owner_id == current_user["id"])
        if period:
            days = {"week": 7, "month": 30, "quarter": 90, "year": 365}
            base = base.filter(QuotationEnhanced.create_time >= datetime.now() - timedelta(days=days.get(period, 30)))

        total = base.count()

        # 状态分布
        by_status = {}
        for s, c in base.with_entities(QuotationEnhanced.quotation_status, func.count(QuotationEnhanced.id)).group_by(QuotationEnhanced.quotation_status).all():
            by_status[s or "未知"] = c

        # 审批分布
        by_approval = {}
        for s, c in base.with_entities(QuotationEnhanced.approval_status, func.count(QuotationEnhanced.id)).group_by(QuotationEnhanced.approval_status).all():
            by_approval[s or "无需审批"] = c

        # 转化统计
        accepted = base.filter(QuotationEnhanced.quotation_status == "accepted").count()
        rejected = base.filter(QuotationEnhanced.quotation_status == "rejected").count()
        pending_review = base.filter(QuotationEnhanced.quotation_status == "under_review").count()
        conversion_rate = round((accepted / (accepted + rejected) * 100), 2) if (accepted + rejected) > 0 else 0

        # 利润分析
        fin = base.with_entities(
            func.sum(QuotationEnhanced.grand_total).label('total_value'),
            func.sum(QuotationEnhanced.gross_profit).label('total_profit'),
            func.avg(QuotationEnhanced.profit_margin_percent).label('avg_margin'),
            func.min(QuotationEnhanced.profit_margin_percent).label('min_margin'),
            func.max(QuotationEnhanced.profit_margin_percent).label('max_margin')
        ).first()

        # 低利润预警数
        low_margin_count = base.filter(QuotationEnhanced.margin_warning == True).count()

        # 版本统计
        version_stats = {}
        for v, c in base.with_entities(QuotationEnhanced.quotation_version, func.count(QuotationEnhanced.id)).group_by(QuotationEnhanced.quotation_version).all():
            version_stats[f"V{v}"] = c

        # 定价策略分布
        by_pricing = {}
        for p, c in base.with_entities(QuotationEnhanced.pricing_strategy, func.count(QuotationEnhanced.id)).group_by(QuotationEnhanced.pricing_strategy).all():
            by_pricing[p or "标准"] = c

        return {
            "code": 200, "message": "success",
            "data": {
                "summary": {
                    "total_quotations": total,
                    "accepted": accepted,
                    "rejected": rejected,
                    "pending_review": pending_review,
                    "conversion_rate": f"{conversion_rate}%"
                },
                "distribution": {
                    "by_status": by_status,
                    "by_approval_status": by_approval,
                    "by_pricing_strategy": by_pricing,
                    "by_version": version_stats
                },
                "profitability_analysis": {
                    "total_quotation_value": float(fin.total_value or 0),
                    "total_gross_profit": float(fin.total_profit or 0),
                    "average_margin": round(float(fin.avg_margin or 0), 2),
                    "best_margin": round(float(fin.max_margin or 0), 2),
                    "worst_margin": round(float(fin.min_margin or 0), 2),
                    "low_margin_warnings": low_margin_count
                }
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== 高级搜索 ==========

@router.post("/search", response_model=dict)
def adv_search(filters: Dict[str, Any] = Body(...), page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100),
               db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    try:
        q = db.query(QuotationEnhanced)
        if current_user["role"] == "sales":
            q = q.filter(QuotationEnhanced.owner_id == current_user["id"])
        logic = filters.get("logic", "and").lower()
        conds = filters.get("conditions", [])
        exprs = []
        for c in conds:
            fld = c.get("field"); op = c.get("operator", "exact"); val = c.get("value")
            vals = c.get("values"); mn = c.get("min"); mx = c.get("max")
            if not hasattr(QuotationEnhanced, fld): continue
            col = getattr(QuotationEnhanced, fld)
            if op == "exact": exprs.append(col == val)
            elif op == "fuzzy": exprs.append(col.like(f"%{_escape_like(str(val))}%", escape='\\'))
            elif op == "range":
                rc = []
                if mn is not None: rc.append(col >= mn)
                if mx is not None: rc.append(col <= mx)
                exprs.append(and_(*rc) if rc else True)
            elif op == "in_list" and vals: exprs.append(col.in_(vals))
            elif op == "is_null": exprs.append(col.is_(None) if val else col.isnot(None))
        if exprs:
            q = q.filter(or_(*exprs) if logic == "or" else and_(*exprs))

        sc = filters.get("sort")
        if sc and hasattr(QuotationEnhanced, sc.get("field")):
            col = getattr(QuotationEnhanced, sc["field"])
            q = q.order_by(asc(col) if sc.get("order") == "asc" else desc(col))
        else:
            q = q.order_by(desc(QuotationEnhanced.create_time))

        total = q.count()
        items = q.offset((page-1)*size).limit(size).all()
        return {"code": 200, "message": "success", "data": {"total": total, "page": page, "size": size, "items": [i.to_dict() for i in items]}}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== 专属功能：创建新版本 ==========

class NewVersionRequest(BaseModel):
    changes_description: str = Field(..., description="变更说明")
    update_fields: Optional[Dict[str, Any]] = Field(None, description="需要更新的字段")


@router.post("/{item_id}/create-new-version", response_model=dict)
def create_new_version(item_id: int, req: NewVersionRequest, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """基于当前报价创建新版本"""
    try:
        original = db.query(QuotationEnhanced).filter(QuotationEnhanced.id == item_id).first()
        if not original:
            raise HTTPException(status_code=404, detail="原报价不存在")
        _check_owner(original, current_user)

        # 记录变更日志
        old_log = []
        if original.version_changes_log:
            try:
                old_log = json.loads(original.version_changes_log) if isinstance(original.version_changes_log, str) else original.version_changes_log
            except:
                old_log = []

        new_version_num = (original.quotation_version or 1) + 1

        # 创建新版本（复制原数据）
        orig_data = original.to_dict()
        orig_data.pop('id', None)
        orig_data.pop('create_time', None)
        orig_data.pop('update_time', None)
        orig_data['parent_quotation_id'] = item_id
        orig_data['quotation_version'] = new_version_num
        orig_data['quotation_status'] = 'draft'
        orig_data['approval_status'] = 'not_required'
        orig_data['owner_id'] = current_user["id"]
        orig_data['view_count'] = 0
        orig_data['sent_via'] = None

        # 应用更新字段
        if req.update_fields:
            for k, v in req.update_fields.items():
                if hasattr(QuotationEnhanced, k):
                    orig_data[k] = v

        # 重算利润
        gt = float(orig_data.get('grand_total') or 0)
        tc = float(orig_data.get('total_cost') or 0)
        orig_data['gross_profit'] = round(gt - tc, 2)
        orig_data['profit_margin_percent'] = round((orig_data['gross_profit'] / gt * 100), 2) if gt > 0 else 0
        orig_data['margin_warning'] = orig_data['profit_margin_percent'] < 20

        # 变更日志条目
        change_entry = {
            "version_from": original.quotation_version,
            "version_to": new_version_num,
            "changes": req.changes_description,
            "changed_by": current_user["id"],
            "changed_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "updated_fields": list(req.update_fields.keys()) if req.update_fields else []
        }
        old_log.append(change_entry)
        orig_data['version_changes_log'] = json.dumps(old_log, ensure_ascii=False)

        new_quote = QuotationEnhanced(**orig_data)
        db.add(new_quote)

        # 更新原报价状态为已被替代
        original.quotation_status = 'superseeded'

        db.commit()
        db.refresh(new_quote)

        return {
            "code": 200, "message": "新版本创建成功",
            "data": {
                "new_quotation_id": new_quote.id,
                "version": new_version_num,
                "parent_id": item_id,
                "status": new_quote.quotation_status,
                "changes_recorded": change_entry
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ========== 专属功能：利润分析详情 ==========

@router.get("/{item_id}/profit-analysis", response_model=dict)
def get_profit_analysis(item_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """报价利润深度分析"""
    try:
        item = db.query(QuotationEnhanced).filter(QuotationEnhanced.id == item_id).first()
        if not item:
            raise HTTPException(status_code=404, detail="不存在")
        _check_owner(item, current_user)

        d = item.to_dict()

        grand_total = float(d.get('grand_total') or 0)
        gross_profit = float(d.get('gross_profit') or 0)
        total_cost = float(d.get('total_cost') or 0)
        margin_pct = float(d.get('profit_margin_percent') or 0)

        # 成本分解
        cost_breakdown = []
        if d.get('cost_breakdown'):
            try:
                cost_breakdown = json.loads(d['cost_breakdown']) if isinstance(d['cost_breakdown'], str) else d['cost_breakdown']
            except:
                pass

        # 竞品对比
        competitor_info = []
        if d.get('competitor_comparison'):
            try:
                competitor_info = json.loads(d['competitor_comparison']) if isinstance(d['competitor_comparison'], str) else d['competitor_comparison']
            except:
                pass

        # 分析评级
        if margin_pct >= 40:
            margin_rating = "优秀"; margin_color = "green"
        elif margin_pct >= 25:
            margin_rating = "良好"; margin_color = "blue"
        elif margin_pct >= 15:
            margin_rating = "一般"; margin_color = "orange"
        else:
            margin_rating = "偏低"; margin_color = "red"

        # 建议
        recommendations = []
        if margin_pct < 20:
            recommendations.append({"priority": "高", "action": "重新评估成本结构，考虑优化方案"})
            recommendations.append({"priority": "高", "action": "与客户协商价格或调整服务范围"})
        if margin_pct < 30 and d.get('discount_type'):
            recommendations.append({"priority": "中", "action": "检查折扣是否合理，考虑减少折扣幅度"})
        if not cost_breakdown:
            recommendations.append({"priority": "低", "action": "补充详细成本分解以便精确核算利润"})

        return {
            "code": 200, "message": "success",
            "data": {
                "quotation_id": item_id,
                "version": d.get('quotation_version'),
                "status": d.get('quotation_status'),
                "profit_metrics": {
                    "revenue": grand_total,
                    "total_cost": total_cost,
                    "gross_profit": gross_profit,
                    "profit_margin_percent": margin_pct,
                    "rating": margin_rating,
                    "rating_color": margin_color,
                    "is_warning": d.get('margin_warning')
                },
                "cost_structure": cost_breakdown,
                "competitor_analysis": competitor_info,
                "pricing_details": {
                    "currency": d.get('currency'),
                    "exchange_rate": d.get('exchange_rate'),
                    "tax_rate": d.get('tax_rate'),
                    "tax_amount": float(d.get('tax_amount') or 0),
                    "pricing_strategy": d.get('pricing_strategy'),
                    "discount_type": d.get('discount_type'),
                    "discount_reason": d.get('discount_reason')
                },
                "recommendations": recommendations,
                "benchmark": {
                    "industry_avg_margin": 28.5,
                    "top_performer_margin": 42.0,
                    "your_margin": margin_pct,
                    "gap_from_industry_avg": round(margin_pct - 28.5, 1)
                }
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== 专属功能：提交审批 ==========

class ApprovalSubmitRequest(BaseModel):
    approver_ids: List[int] = Field(..., description="审批人ID列表")
    notes: Optional[str] = Field(None, description="备注说明")
    urgency: Optional[str] = Field("normal", description="紧急程度 normal/high/urgent")


@router.post("/{item_id}/submit-for-approval", response_model=dict)
def submit_for_approval(item_id: int, req: ApprovalSubmitRequest, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """提交报价审批"""
    try:
        item = db.query(QuotationEnhanced).filter(QuotationEnhanced.id == item_id).first()
        if not item:
            raise HTTPException(status_code=404, detail="不存在")
        _check_owner(item, current_user)

        # 校验利润率是否需要审批
        margin = float(item.profit_margin_percent or 100)
        if margin >= 20:
            return {"code": 200, "message": "该报价利润率正常，无需审批", "data": {"approval_required": False, "current_margin": margin}}

        # 设置审批状态
        item.approval_status = "pending"

        # 记录审批历史
        history = []
        if item.approval_history:
            try:
                history = json.loads(item.approval_history) if isinstance(item.approval_history, str) else item.approval_history
            except:
                history = []

        history.append({
            "action": "submitted",
            "approver_ids": req.approver_ids,
            "submitted_by": current_user["id"],
            "submitted_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "notes": req.notes,
            "urgency": req.urgency,
            "quotation_value": float(item.grand_total or 0),
            "margin_percent": margin
        })
        item.approval_history = json.dumps(history, ensure_ascii=False)

        db.commit()
        db.refresh(item)

        return {
            "code": 200, "message": "已提交审批",
            "data": {
                "quotation_id": item_id,
                "approval_status": "pending",
                "approvers": req.approver_ids,
                "submitted_at": datetime.now().isoformat(),
                "urgency": req.urgency,
                "estimated_approval_time": "1-3个工作日" if req.urgency == "normal" else ("4-8小时" if req.urgency == "high" else "2小时内")
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
