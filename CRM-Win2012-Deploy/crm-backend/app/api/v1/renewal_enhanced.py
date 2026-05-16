"""
增强版续费管理 API 路由模块

基于 RenewalEnhanced 模型，支持30个扩展专业字段。
提供客户生命周期价值分析、流失风险预测、续费方案生成等功能。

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
from app.models.all_enhanced_core_models import RenewalEnhanced
from app.schemas.renewal_schema_enhanced import (
    RenewalCreate, RenewalUpdate, RenewalResponse
)

router = APIRouter(prefix="/api/enhanced/renewal", tags=["续费增强管理"])


def _check_owner(item: RenewalEnhanced, current_user: dict):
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
    contract_id: Optional[int] = None,
    customer_id: Optional[int] = None,
    negotiation_status: Optional[str] = None,
    pricing_strategy: Optional[str] = None,
    min_risk_score: Optional[int] = Query(None, ge=0, le=100),
    max_risk_score: Optional[int] = Query(None, ge=0, le=100),
    min_health_score: Optional[int] = Query(None, ge=0, le=100),
    churn_prediction: Optional[str] = None,
    sort_field: Optional[str] = None, sort_order: str = "desc",
    db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)
):
    """增强版续费列表查询 - 支持流失风险、健康度等多维筛选"""
    try:
        q = db.query(RenewalEnhanced)
        if keyword:
            e = _escape_like(keyword)
            q = q.filter(or_(
                RenewalEnhanced.our_unique_value_proposition.like(f"%{e}%", escape='\\'),
                RenewalEnhanced.key_negotiating_points.like(f"%{e}%", escape='\\')
            ))
        if contract_id: q = q.filter(RenewalEnhanced.contract_id == contract_id)
        if customer_id: q = q.filter(RenewalEnhanced.customer_id == customer_id)
        if negotiation_status: q = q.filter(RenewalEnhanced.renewal_negotiation_status == negotiation_status)
        if pricing_strategy: q = q.filter(RenewalEnhanced.pricing_strategy == pricing_strategy)
        if min_risk_score is not None: q = q.filter(RenewalEnhanced.risk_of_churn_score >= min_risk_score)
        if max_risk_score is not None: q = q.filter(RenewalEnhanced.risk_of_churn_score <= max_risk_score)
        if min_health_score is not None: q = q.filter(RenewalEnhanced.customer_health_score >= min_health_score)

        if current_user["role"] == "sales":
            q = q.filter(RenewalEnhanced.owner_id == current_user["id"])

        total = q.count()
        valid_sorts = ['create_time', 'risk_of_churn_score', 'customer_health_score',
                       'proposed_renewal_value', 'lcv_lifetime_customer_value']
        if sort_field in valid_sorts:
            c = getattr(RenewalEnhanced, sort_field)
            q = q.order_by(asc(c) if sort_order == "asc" else desc(c))
        else:
            q = q.order_by(desc(RenewalEnhanced.create_time))

        items = q.offset((page-1)*size).limit(size).all()

        # 聚合统计
        sq = db.query(RenewalEnhanced)
        if current_user["role"] == "sales":
            sq = sq.filter(RenewalEnhanced.owner_id == current_user["id"])

        by_status = {}
        for s, c in sq.with_entities(RenewalEnhanced.renewal_negotiation_status, func.count(RenewalEnhanced.id)).group_by(RenewalEnhanced.renewal_negotiation_status).all():
            by_status[s or "未开始"] = c

        by_strategy = {}
        for s, c in sq.with_entities(RenewalEnhanced.pricing_strategy, func.count(RenewalEnhanced.id)).group_by(RenewalEnhanced.pricing_strategy).all():
            by_strategy[s or "未设置"] = c

        fin = sq.with_entities(
            func.sum(RenewalEnhanced.proposed_renewal_value).label('total_proposed'),
            func.sum(RenewalEnhanced.lcv_lifetime_customer_value).label('total_lcv'),
            func.avg(RenewalEnhanced.risk_of_churn_score).label('avg_risk'),
            func.avg(RenewalEnhanced.customer_health_score).label('avg_health')
        ).first()

        # 高风险客户（流失风险>70）
        high_risk = sq.filter(RenewalEnhanced.risk_of_churn_score > 70).count()

        return {
            "code": 200, "message": "success",
            "data": {
                "total": total, "page": page, "size": size,
                "items": [i.to_dict() for i in items],
                "stats": {
                    "by_negotiation_status": by_status,
                    "by_pricing_strategy": by_strategy,
                    "financial_summary": {
                        "total_proposed_renewal_value": float(fin.total_proposed or 0),
                        "total_lcv": float(fin.total_lcv or 0),
                        "average_risk_score": round(float(fin.avg_risk or 0), 1),
                        "average_health_score": round(float(fin.avg_health or 0), 1)
                    },
                    "high_risk_count": high_risk
                }
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== 详情 ==========

@router.get("/{item_id}", response_model=dict)
def get_detail(item_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """获取续费详情"""
    try:
        item = db.query(RenewalEnhanced).filter(RenewalEnhanced.id == item_id).first()
        if not item:
            raise HTTPException(status_code=404, detail="不存在")
        _check_owner(item, current_user)
        d = item.to_dict()
        for f in ['value_added_services', 'churn_risk_factors', 'competing_vendors_considered',
                   'expansion_opportunities', 'previous_renewals_history']:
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
def create_item(item: RenewalCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """创建续费记录"""
    try:
        d = item.model_dump()
        d['owner_id'] = current_user["id"]
        for jf in ['value_added_services', 'churn_risk_factors', 'competing_vendors_considered',
                   'expansion_opportunities', 'previous_renewals_history']:
            if jf in d and isinstance(d[jf], list):
                d[jf] = json.dumps(d[jf], ensure_ascii=False)
        new_item = RenewalEnhanced(**d)
        db.add(new_item); db.commit(); db.refresh(new_item)
        return {"code": 200, "message": "创建成功", "data": new_item.to_dict()}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ========== 更新 ==========

@router.put("/{item_id}", response_model=dict)
def update_item(item_id: int, item: RenewalUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    try:
        db_item = db.query(RenewalEnhanced).filter(RenewalEnhanced.id == item_id).first()
        if not db_item:
            raise HTTPException(status_code=404, detail="不存在")
        _check_owner(db_item, current_user)
        ud = item.model_dump(exclude_unset=True)
        for jf in ['value_added_services', 'churn_risk_factors', 'competing_vendors_considered',
                   'expansion_opportunities', 'previous_renewals_history']:
            if jf in ud and isinstance(ud[jf], list):
                ud[jf] = json.dumps(ud[jf], ensure_ascii=False)
        for k, v in ud.items():
            setattr(db_item, k, v)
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
        item = db.query(RenewalEnhanced).filter(RenewalEnhanced.id == item_id).first()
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
        q = db.query(RenewalEnhanced).filter(RenewalEnhanced.id.in_(req.ids))
        if current_user["role"] == "sales":
            q = q.filter(RenewalEnhanced.owner_id == current_user["id"])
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
                try: i.renewal_negotiation_status = status; ok += 1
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
    """续费统计分析 - LCV、流失预测、健康度"""
    try:
        base = db.query(RenewalEnhanced)
        if current_user["role"] == "sales":
            base = base.filter(RenewalEnhanced.owner_id == current_user["id"])
        if period:
            days = {"week": 7, "month": 30, "quarter": 90, "year": 365}
            base = base.filter(RenewalEnhanced.create_time >= datetime.now() - timedelta(days=days.get(period, 30)))

        total = base.count()

        # 流失风险分布
        risk_ranges = {
            "低风险(0-30)": base.filter(RenewalEnhanced.risk_of_churn_score.between(0, 30)).count(),
            "中风险(31-60)": base.filter(RenewalEnhanced.risk_of_churn_score.between(31, 60)).count(),
            "高风险(61-80)": base.filter(RenewalEnhanced.risk_of_churn_score.between(61, 80)).count(),
            "极高风险(81-100)": base.filter(RenewalEnhanced.risk_of_churn_score > 80).count(),
        }

        # 健康度分布
        health_ranges = {
            "优秀(81-100)": base.filter(RenewalEnhanced.customer_health_score.between(81, 100)).count(),
            "良好(61-80)": base.filter(RenewalEnhanced.customer_health_score.between(61, 80)).count(),
            "一般(41-60)": base.filter(RenewalEnhanced.customer_health_score.between(41, 60)).count(),
            "需关注(0-40)": base.filter(RenewalEnhanced.customer_health_score < 41).count(),
        }

        # 谈判状态分布
        by_nego_status = {}
        for s, c in base.with_entities(RenewalEnhanced.renewal_negotiation_status, func.count(RenewalEnhanced.id)).group_by(RenewalEnhanced.renewal_negotiation_status).all():
            by_nego_status[s or "未开始"] = c

        # 定价策略分布
        by_pricing = {}
        for p, c in base.with_entities(RenewalEnhanced.pricing_strategy, func.count(RenewalEnhanced.id)).group_by(RenewalEnhanced.pricing_strategy).all():
            by_pricing[p or "未设置"] = c

        # 财务汇总
        fin = base.with_entities(
            func.sum(RenewalEnhanced.proposed_renewal_value).label('proposed'),
            func.sum(RenewalEnhanced.original_contract_value).label('original'),
            func.sum(RenewalEnhanced.revenue_impact_if_lost).label('at_risk'),
            func.sum(RenewalEnhanced.lcv_lifetime_customer_value).label('lcv'),
            func.avg(RenewalEnhanced.risk_of_churn_score).label('avg_risk'),
            func.avg(RenewalEnhanced.customer_health_score).label('avg_health')
        ).first()

        # 增长潜力
        high_growth = base.filter(RenewalEnhanced.account_growth_potential == "high").count()

        return {
            "code": 200, "message": "success",
            "data": {
                "summary": {
                    "total_renewals": total,
                    "period": period or "全部"
                },
                "risk_analysis": risk_ranges,
                "health_distribution": health_ranges,
                "distribution": {
                    "by_negotiation_status": by_nego_status,
                    "by_pricing_strategy": by_pricing
                },
                "financial_metrics": {
                    "total_proposed_renewal_value": float(fin.proposed or 0),
                    "total_original_contract_value": float(fin.original or 0),
                    "revenue_at_risk": float(fin.at_risk or 0),
                    "total_lcv": float(fin.lcv or 0),
                    "average_risk_score": round(float(fin.avg_risk or 0), 1),
                    "average_health_score": round(float(fin.avg_health or 0), 1)
                },
                "growth_potential": {
                    "high_growth_accounts": high_growth,
                    "high_growth_percentage": round((high_growth / total * 100), 2) if total > 0 else 0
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
        q = db.query(RenewalEnhanced)
        if current_user["role"] == "sales":
            q = q.filter(RenewalEnhanced.owner_id == current_user["id"])
        logic = filters.get("logic", "and").lower()
        conds = filters.get("conditions", [])
        exprs = []
        for c in conds:
            fld = c.get("field"); op = c.get("operator", "exact"); val = c.get("value")
            vals = c.get("values"); mn = c.get("min"); mx = c.get("max")
            if not hasattr(RenewalEnhanced, fld): continue
            col = getattr(RenewalEnhanced, fld)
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
        if sc and hasattr(RenewalEnhanced, sc.get("field")):
            col = getattr(RenewalEnhanced, sc["field"])
            q = q.order_by(asc(col) if sc.get("order") == "asc" else desc(col))
        else:
            q = q.order_by(desc(RenewalEnhanced.create_time))

        total = q.count()
        items = q.offset((page-1)*size).limit(size).all()
        return {"code": 200, "message": "success", "data": {"total": total, "page": page, "size": size, "items": [i.to_dict() for i in items]}}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== 专属功能：LCV价值分析 ==========

@router.get("/{item_id}/lcv-analysis", response_model=dict)
def get_lcv_analysis(item_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """客户生命周期价值(LCV)深度分析"""
    try:
        item = db.query(RenewalEnhanced).filter(RenewalEnhanced.id == item_id).first()
        if not item:
            raise HTTPException(status_code=404, detail="不存在")
        _check_owner(item, current_user)

        d = item.to_dict()

        lcv = float(d.get('lcv_lifetime_customer_value') or 0)
        historical_revenue = float(d.get('historical_total_revenue') or 0)
        contract_count = d.get('historical_contract_count') or 0
        avg_length = float(d.get('avg_contract_length_months') or 12)
        current_monthly = float(d.get('current_monthly_value') or 0)
        proposed = float(d.get('proposed_renewal_value') or 0)
        revenue_at_risk = float(d.get('revenue_impact_if_lost') or 0)

        # 计算关键指标
        retention_rate = (contract_count / (contract_count + 1)) * 100 if contract_count > 0 else 0
        annual_revenue = current_monthly * 12
        lcv_multiple = round(lcv / annual_revenue, 2) if annual_revenue > 0 else 0
        growth_rate = ((proposed - current_monthly * avg_length) / (current_monthly * avg_length) * 100) if (current_monthly * avg_length) > 0 else 0

        # 历史续费记录
        history = []
        if d.get('previous_renewals_history'):
            try:
                history = json.loads(d['previous_renewals_history']) if isinstance(d['previous_renewals_history'], str) else d['previous_renewals_history']
            except:
                pass

        return {
            "code": 200, "message": "success",
            "data": {
                "renewal_id": item_id,
                "contract_id": d.get('contract_id'),
                "customer_id": d.get('customer_id'),
                "lcv_metrics": {
                    "lifetime_customer_value": lcv,
                    "historical_total_revenue": historical_revenue,
                    "current_annual_run_rate": annual_revenue,
                    "proposed_renewal_value": proposed,
                    "revenue_at_risk_if_churn": revenue_at_risk,
                    "lcv_multiple": lcv_multiple,
                    "interpretation": "高价值客户" if lcv_multiple > 3 else ("中等价值" if lcv_multiple > 1.5 else "待发展")
                },
                "retention_analysis": {
                    "historical_contract_count": contract_count,
                    "average_contract_length_months": avg_length,
                    "estimated_retention_rate": f"{round(retention_rate, 1)}%",
                    "loyalty_level": "忠诚" if contract_count >= 3 else ("稳定" if contract_count >= 2 else "新客户")
                },
                "growth_potential": {
                    "current_monthly_value": current_monthly,
                    "proposed_renewal_value": proposed,
                    "growth_rate": f"{round(growth_rate, 1)}%",
                    "account_growth_potential": d.get('account_growth_potential', "medium"),
                    "expansion_opportunities": d.get('expansion_opportunities')
                },
                "renewal_history": history[-5:] if history else [],
                "recommendations": [
                    "重点维护，提供VIP服务" if lcv_multiple > 3 else ("适度投入，关注增长机会" if growth_rate > 10 else "评估投入产出比")
                ]
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== 专属功能：生成续费方案 ==========

class ProposalRequest(BaseModel):
    include_value_added_services: bool = Field(True, description="是否包含增值服务")
    custom_discount_percent: Optional[float] = Field(None, ge=0, le=50, description="自定义折扣")
    proposal_term_months: Optional[int] = Field(None, ge=1, le=60, description="方案期限（月）")
    notes: Optional[str] = None


@router.post("/{item_id}/generate-renewal-proposal", response_model=dict)
def generate_proposal(item_id: int, req: ProposalRequest, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """智能生成续费方案"""
    try:
        item = db.query(RenewalEnhanced).filter(RenewalEnhanced.id == item_id).first()
        if not item:
            raise HTTPException(status_code=404, detail="不存在")
        _check_owner(item, current_user)

        d = item.to_dict()
        original_value = float(d.get('original_contract_value') or 0)
        current_monthly = float(d.get('current_monthly_value') or 0)
        original_term = d.get('contract_length_months_original') or 12
        proposed_term = req.proposal_term_months or original_term

        # 基础价格计算
        base_annual = current_monthly * 12
        base_proposal = base_annual * (proposed_term / 12)

        # 增值服务
        value_added_services = []
        vas_total = 0
        if req.include_value_added_services and d.get('value_added_services'):
            try:
                vas = json.loads(d['value_added_services']) if isinstance(d['value_added_services'], str) else d['value_added_services']
                for svc in vas:
                    price = float(svc.get('discounted_price', svc.get('original_price', 0)) or 0)
                    value_added_services.append({
                        **svc,
                        "included_in_proposal": True,
                        "price": price
                    })
                    vas_total += price
            except:
                pass

        subtotal = base_proposal + vas_total

        # 折扣处理
        discount_pct = float(d.get('proposed_discount_percent') or 0)
        if req.custom_discount_percent is not None:
            discount_pct = req.custom_discount_percent
        discount_amount = round(subtotal * discount_pct / 100, 2)
        final_price = round(subtotal - discount_amount, 2)

        # 月均价格
        monthly_equivalent = round(final_price / proposed_term, 2)

        # 与原合同对比
        savings_or_increase = final_price - original_value
        change_pct = round((savings_or_increase / original_value * 100), 2) if original_value > 0 else 0

        proposal_data = {
            "proposal_id": f"PROP-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "generated_at": datetime.now().isoformat(),
            "pricing_summary": {
                "base_service_annual": round(base_annual, 2),
                "term_months": proposed_term,
                "base_proposal_amount": round(base_proposal, 2),
                "value_added_services_total": round(vas_total, 2),
                "subtotal": round(subtotal, 2),
                "discount_percent": discount_pct,
                "discount_amount": discount_amount,
                "final_proposal_price": final_price,
                "monthly_equivalent": monthly_equivalent
            },
            "comparison_with_original": {
                "original_contract_value": original_value,
                "original_term_months": original_term,
                "difference": round(savings_or_increase, 2),
                "change_percentage": f"{change_pct:+.1f}%"
            },
            "included_services": value_added_services,
            "value_proposition": d.get('our_unique_value_proposition', ''),
            "notes": req.notes,
            "valid_until": (date.today() + timedelta(days=30)).strftime('%Y-%m-%d')
        }

        # 更新续费记录
        item.proposed_renewal_value = final_price
        item.proposed_contract_length = proposed_term
        item.proposed_discount_percent = discount_pct
        item.proposed_discount_amount = discount_amount
        item.renewal_negotiation_status = "in_progress"
        db.commit()

        return {
            "code": 200, "message": "续费方案生成成功",
            "data": proposal_data
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ========== 专属功能：流失预测名单 ==========

@router.get("/churn-prediction-list", response_model=dict)
def get_churn_prediction_list(
    min_risk_score: int = Query(60, ge=0, le=100, description="最低风险分数"),
    limit: int = Query(20, ge=1, le=100, description="返回数量限制"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取流失预测名单 - 按风险分数排序"""
    try:
        q = db.query(RenewalEnhanced).filter(
            RenewalEnhanced.risk_of_churn_score >= min_risk_score
        )
        if current_user["role"] == "sales":
            q = q.filter(RenewalEnhanced.owner_id == current_user["id"])

        q = q.order_by(desc(RenewalEnhanced.risk_of_churn_score)).limit(limit)
        items = q.all()

        predictions = []
        for item in items:
            d = item.to_dict()
            risk_factors = []
            if d.get('churn_risk_factors'):
                try:
                    risk_factors = json.loads(d['churn_risk_factors']) if isinstance(d['churn_risk_factors'], str) else d['churn_risk_factors']
                except:
                    pass

            competitors = []
            if d.get('competing_vendors_considered'):
                try:
                    competitors = json.loads(d['competing_vendors_considered']) if isinstance(d['competing_vendors_considered'], str) else d['competing_vendors_considered']
                except:
                    pass

            predictions.append({
                "renewal_id": item.id,
                "contract_id": d.get('contract_id'),
                "customer_id": d.get('customer_id'),
                "risk_score": d.get('risk_of_churn_score'),
                "risk_level": "critical" if d.get('risk_of_churn_score', 0) > 80 else ("high" if d.get('risk_of_churn_score', 0) > 60 else "medium"),
                "health_score": d.get('customer_health_score'),
                "negotiation_status": d.get('renewal_negotiation_status'),
                "revenue_at_risk": float(d.get('revenue_impact_if_lost') or 0),
                "top_risk_factors": risk_factors[:3],
                "competitors_considering": competitors[:3],
                "recommended_action": "立即介入" if d.get('risk_of_churn_score', 0) > 80 else ("优先跟进" if d.get('risk_of_churn_score', 0) > 70 else "制定挽留策略")
            })

        return {
            "code": 200, "message": "success",
            "data": {
                "total_high_risk": len(predictions),
                "threshold_applied": f">= {min_risk_score}",
                "predictions": predictions,
                "summary": {
                    "critical_risk": sum(1 for p in predictions if p['risk_level'] == 'critical'),
                    "high_risk": sum(1 for p in predictions if p['risk_level'] == 'high'),
                    "total_revenue_at_risk": sum(p['revenue_at_risk'] for p in predictions)
                }
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
