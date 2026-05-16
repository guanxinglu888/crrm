"""
增强版回访跟进 API 路由模块

基于 FollowUpEnhanced 模型，支持28个扩展专业字段。
提供客户满意度管理、NPS分析、流失风险检测等功能。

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
from app.models.all_enhanced_core_models import FollowUpEnhanced
from app.schemas.followup_schema_enhanced import (
    FollowUpCreateEnhanced, FollowUpUpdateEnhanced, FollowUpResponseEnhanced
)

router = APIRouter(prefix="/api/enhanced/followup", tags=["回访增强管理"])


def _check_owner(item: FollowUpEnhanced, current_user: dict):
    if current_user["role"] not in ["admin", "sales_manager"]:
        if hasattr(item, 'follow_person') and item.follow_person != current_user["id"]:
            raise HTTPException(status_code=403, detail="权限不足")


def _escape_like(kw):
    return kw.replace('%', '\\%').replace('_', '\\_')


# ========== 列表查询 ==========

@router.get("/", response_model=dict)
@router.get("/list", response_model=dict)
def get_followup_list(
    page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100),
    keyword: Optional[str] = None,
    customer_id: Optional[int] = None,
    follow_channel: Optional[str] = None,
    follow_purpose: Optional[str] = None,
    follow_result: Optional[str] = None,
    nps_category: Optional[str] = None,
    min_nps: Optional[int] = Query(None, ge=-100, le=100),
    max_nps: Optional[int] = Query(None, ge=-100, le=100),
    customer_mood: Optional[str] = None,
    min_satisfaction: Optional[int] = Query(None, ge=1, le=10),
    has_complaint: Optional[bool] = None,
    sort_field: Optional[str] = None, sort_order: str = "desc",
    db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)
):
    """增强版回访列表查询 - 支持NPS、满意度、情绪等多维筛选"""
    try:
        q = db.query(FollowUpEnhanced)
        if keyword:
            e = _escape_like(keyword)
            q = q.filter(or_(
                FollowUpEnhanced.product_usage_feedback.like(f"%{e}%", escape='\\'),
                FollowUpEnhanced.complaint_details.like(f"%{e}%", escape='\\')
            ))
        if customer_id: q = q.filter(FollowUpEnhanced.customer_id == customer_id)
        if follow_channel: q = q.filter(FollowUpEnhanced.follow_channel == follow_channel)
        if follow_purpose: q = q.filter(FollowUpEnhanced.follow_purpose == follow_purpose)
        if follow_result: q = q.filter(FollowUpEnhanced.follow_result == follow_result)
        if nps_category: q = q.filter(FollowUpEnhanced.nps_category == nps_category)
        if min_nps is not None: q = q.filter(FollowUpEnhanced.nps_score >= min_nps)
        if max_nps is not None: q = q.filter(FollowUpEnhanced.nps_score <= max_nps)
        if customer_mood: q = q.filter(FollowUpEnhanced.customer_mood == customer_mood)
        if min_satisfaction is not None:
            q = q.filter(FollowUpEnhanced.satisfaction_overall_experience >= min_satisfaction)
        if has_complaint is True:
            q = q.filter(FollowUpEnhanced.complaint_details.isnot(None))
        elif has_complaint is False:
            q = q.filter(or_(FollowUpEnhanced.complaint_details.is_(None), FollowUpEnhanced.complaint_details == ""))

        if current_user["role"] == "sales":
            q = q.filter(FollowUpEnhanced.follow_person == current_user["id"])

        total = q.count()
        valid_sorts = ['create_time', 'nps_score', 'satisfaction_overall_experience', 'follow_duration_minutes']
        if sort_field in valid_sorts:
            c = getattr(FollowUpEnhanced, sort_field)
            q = q.order_by(asc(c) if sort_order == "asc" else desc(c))
        else:
            q = q.order_by(desc(FollowUpEnhanced.create_time))

        items = q.offset((page-1)*size).limit(size).all()

        # 聚合统计
        sq = db.query(FollowUpEnhanced)
        if current_user["role"] == "sales":
            sq = sq.filter(FollowUpEnhanced.follow_person == current_user["id"])

        by_channel = {}
        for ch, ct in sq.with_entities(FollowUpEnhanced.follow_channel, func.count(FollowUpEnhanced.id)).group_by(FollowUpEnhanced.follow_channel).all():
            by_channel[ch or "未知"] = ct

        by_mood = {}
        for m, ct in sq.with_entities(FollowUpEnhanced.customer_mood, func.count(FollowUpEnhanced.id)).group_by(FollowUpEnhanced.customer_mood).all():
            by_mood[m or "未知"] = ct

        by_nps_cat = {}
        for nc, ct in sq.with_entities(FollowUpEnhanced.nps_category, func.count(FollowUpEnhanced.id)).group_by(FollowUpEnhanced.nps_category).all():
            by_nps_cat[nc or "未评分"] = ct

        avg_nps = sq.with_entities(func.avg(FollowUpEnhanced.nps_score)).scalar() or 0
        avg_sat = sq.with_entities(func.avg(FollowUpEnhanced.satisfaction_overall_experience)).scalar() or 0

        # 推荐者/贬损者统计
        promoters = sq.filter(FollowUpEnhanced.nps_score >= 70).count()
        detractors = sq.filter(FollowUpEnhanced.nps_score < 0).count()

        return {
            "code": 200, "message": "success",
            "data": {
                "total": total, "page": page, "size": size,
                "items": [i.to_dict() for i in items],
                "stats": {
                    "by_channel": by_channel,
                    "by_customer_mood": by_mood,
                    "by_nps_category": by_nps_cat,
                    "average_nps": round(float(avg_nps), 1),
                    "average_satisfaction": round(float(avg_sat), 1),
                    "promoters_count": promoters,
                    "detractors_count": detractors
                }
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== 详情 ==========

@router.get("/{item_id}", response_model=dict)
def get_detail(item_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """获取回访详情"""
    try:
        item = db.query(FollowUpEnhanced).filter(FollowUpEnhanced.id == item_id).first()
        if not item:
            raise HTTPException(status_code=404, detail="不存在")
        _check_owner(item, current_user)
        d = item.to_dict()
        for f in ['action_items', 'churn_risk_indicators', 'feature_request_list']:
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
def create_item(item: FollowUpCreateEnhanced, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """创建回访记录"""
    try:
        d = item.model_dump()
        d['follow_person'] = current_user["id"]
        for jf in ['action_items', 'churn_risk_indicators', 'feature_request_list']:
            if jf in d and isinstance(d[jf], list):
                d[jf] = json.dumps(d[jf], ensure_ascii=False)

        new_item = FollowUpEnhanced(**d)
        db.add(new_item)
        db.commit()
        db.refresh(new_item)
        return {"code": 200, "message": "创建成功", "data": new_item.to_dict()}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ========== 更新 ==========

@router.put("/{item_id}", response_model=dict)
def update_item(item_id: int, item: FollowUpUpdateEnhanced, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    try:
        db_item = db.query(FollowUpEnhanced).filter(FollowUpEnhanced.id == item_id).first()
        if not db_item:
            raise HTTPException(status_code=404, detail="不存在")
        _check_owner(db_item, current_user)
        ud = item.model_dump(exclude_unset=True)
        for jf in ['action_items', 'churn_risk_indicators', 'feature_request_list']:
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
        item = db.query(FollowUpEnhanced).filter(FollowUpEnhanced.id == item_id).first()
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
        q = db.query(FollowUpEnhanced).filter(FollowUpEnhanced.id.in_(req.ids))
        if current_user["role"] == "sales":
            q = q.filter(FollowUpEnhanced.follow_person == current_user["id"])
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
    """回访统计分析 - NPS、满意度、流失风险"""
    try:
        base = db.query(FollowUpEnhanced)
        if current_user["role"] == "sales":
            base = base.filter(FollowUpEnhanced.follow_person == current_user["id"])
        if period:
            days = {"week": 7, "month": 30, "quarter": 90, "year": 365}
            base = base.filter(FollowUpEnhanced.create_time >= datetime.now() - timedelta(days=days.get(period, 30)))

        total = base.count()

        # NPS统计
        nps_scores = [s for (s,) in base.with_entities(FollowUpEnhanced.nps_score).all() if s is not None]
        promoters = sum(1 for s in nps_scores if s >= 70)
        passive = sum(1 for s in nps_scores if 0 <= s < 70)
        detractors = sum(1 for s in nps_scores if s < 0)
        nps_value = ((promoters - detractors) / len(nps_scores) * 100) if nps_scores else 0

        # 满意度各维度平均
        sat_fields = [
            ('satisfaction_product_quality', '产品质量'),
            ('satisfaction_service_responsiveness', '服务响应'),
            ('satisfaction_technical_support', '技术支持'),
            ('satisfaction_value_for_money', '性价比'),
            ('satisfaction_overall_experience', '整体体验'),
            ('satisfaction_ease_of_use', '易用性'),
            ('satisfaction_documentation', '文档资料'),
            ('satisfaction_training_quality', '培训质量')
        ]
        satisfaction_breakdown = {}
        for field, label in sat_fields:
            avg = base.with_entities(func.avg(getattr(FollowUpEnhanced, field))).scalar() or 0
            satisfaction_breakdown[label] = round(float(avg), 1)

        # 情绪分布
        by_mood = {}
        for m, c in base.with_entities(FollowUpEnhanced.customer_mood, func.count(FollowUpEnhanced.id)).group_by(FollowUpEnhanced.customer_mood).all():
            by_mood[m or "未记录"] = c

        # 渠道分布
        by_channel = {}
        for ch, c in base.with_entities(FollowUpEnhanced.follow_channel, func.count(FollowUpEnhanced.id)).group_by(FollowUpEnhanced.follow_channel).all():
            by_channel[ch or "未知"] = c

        # 流失风险指标
        churn_detected = base.filter(
            or_(
                FollowUpEnhanced.upsell_opportunity_detected == False,
                FollowUpEnhanced.customer_mood == 'negative',
                FollowUpEnhanced.customer_mood == 'frustrated'
            )
        ).count()

        # 增购机会
        upsell_count = base.filter(FollowUpEnhanced.upsell_opportunity_detected == True).count()

        return {
            "code": 200, "message": "success",
            "data": {
                "summary": {"total_followups": total, "period": period or "全部"},
                "nps_analysis": {
                    "score": round(nps_value, 1),
                    "promoters": promoters,
                    "passive": passive,
                    "detractors": detractors,
                    "response_count": len(nps_scores)
                },
                "satisfaction_breakdown": satisfaction_breakdown,
                "distribution": {"by_mood": by_mood, "by_channel": by_channel},
                "business_intelligence": {
                    "churn_risk_indicators_detected": churn_detected,
                    "upsell_opportunities_found": upsell_count,
                    "cross_sell_opportunities": base.filter(FollowUpEnhanced.cross_sell_opportunity_detected == True).count(),
                    "referral_potential": base.filter(FollowUpEnhanced.referral_potential == True).count()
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
        q = db.query(FollowUpEnhanced)
        if current_user["role"] == "sales":
            q = q.filter(FollowUpEnhanced.follow_person == current_user["id"])
        logic = filters.get("logic", "and").lower()
        conds = filters.get("conditions", [])
        exprs = []
        for c in conds:
            fld = c.get("field"); op = c.get("operator", "exact"); val = c.get("value")
            vals = c.get("values"); mn = c.get("min"); mx = c.get("max")
            if not hasattr(FollowUpEnhanced, fld): continue
            col = getattr(FollowUpEnhanced, fld)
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
        if sc and hasattr(FollowUpEnhanced, sc.get("field")):
            col = getattr(FollowUpEnhanced, sc["field"])
            q = q.order_by(asc(col) if sc.get("order") == "asc" else desc(col))
        else:
            q = q.order_by(desc(FollowUpEnhanced.create_time))

        total = q.count()
        items = q.offset((page-1)*size).limit(size).all()
        return {"code": 200, "message": "success", "data": {"total": total, "page": page, "size": size, "items": [i.to_dict() for i in items]}}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== 专属功能：NPS报告 ==========

@router.get("/{item_id}/nps-report", response_model=dict)
def get_nps_report(item_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """生成NPS详细报告"""
    try:
        item = db.query(FollowUpEnhanced).filter(FollowUpEnhanced.id == item_id).first()
        if not item:
            raise HTTPException(status_code=404, detail="不存在")
        _check_owner(item, current_user)

        d = item.to_dict()
        nps = d.get('nps_score') or 0

        category = "推荐者(Promoter)" if nps >= 70 else ("被动者(Passive)" if nps >= 0 else "贬损者(Detractor)")

        sat_data = {
            "产品质量": d.get('satisfaction_product_quality'),
            "服务响应": d.get('satisfaction_service_responsiveness'),
            "技术支持": d.get('satisfaction_technical_support'),
            "性价比": d.get('satisfaction_value_for_money'),
            "整体体验": d.get('satisfaction_overall_experience'),
            "易用性": d.get('satisfaction_ease_of_use'),
            "文档资料": d.get('satisfaction_documentation'),
            "培训质量": d.get('satisfaction_training_quality'),
        }

        weak_points = [(k, v) for k, v in sat_data.items() if v is not None and v <= 5]
        strong_points = [(k, v) for k, v in sat_data.items() if v is not None and v >= 8]

        recommendations = []
        if nps < 0:
            recommendations.append({"priority": "紧急", "action": "立即安排深度回访，了解不满原因"})
            recommendations.append({"priority": "高", "action": "指定专人负责问题跟踪和解决"})
        elif nps < 70:
            recommendations.append({"priority": "中", "action": "优化薄弱环节的服务质量"})
        if weak_points:
            recommendations.append({"priority": "高", "action": f"重点改进: {', '.join([k for k, _ in weak_points[:3]])}"})

        return {
            "code": 200, "message": "success",
            "data": {
                "followup_id": item_id,
                "customer_id": d.get('customer_id'),
                "nps_score": nps,
                "category": category,
                "category_description": {
                    "promoter": "高度满意，会主动推荐给他人",
                    "passive": "基本满意但不会主动推荐",
                    "detractor": "不满意，可能传播负面评价"
                }.get(category.lower().split('(')[0].lower(), ""),
                "satisfaction_radar": sat_data,
                "strengths": strong_points,
                "weaknesses": weak_points,
                "customer_mood": d.get('customer_mood'),
                "feedback_summary": {
                    "product_feedback": d.get('product_usage_feedback'),
                    "complaints": d.get('complaint_details'),
                    "compliments": d.get('compliment_details')
                },
                "recommendations": recommendations
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== 专属功能：流失风险检测 ==========

@router.post("/{item_id}/detect-churn-risk", response_model=dict)
def detect_churn_risk(item_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """智能流失风险检测"""
    try:
        item = db.query(FollowUpEnhanced).filter(FollowUpEnhanced.id == item_id).first()
        if not item:
            raise HTTPException(status_code=404, detail="不存在")
        _check_owner(item, current_user)

        d = item.to_dict()

        risk_factors = []
        risk_score = 0

        # 检测因素1：NPS评分
        nps = d.get('nps_score') or 50
        if nps < 0:
            risk_score += 30
            risk_factors.append({"factor": "NPS为负值", "severity": "critical", "score_impact": 30, "description": f"NPS={nps}，属于贬损者，流失风险极高"})
        elif nps < 40:
            risk_score += 15
            risk_factors.append({"factor": "NPS偏低", "severity": "high", "score_impact": 15, "description": f"NPS={nps}，接近贬损者区间"})

        # 检测因素2：客户情绪
        mood = d.get('customer_mood')
        if mood == 'frustrated':
            risk_score += 25
            risk_factors.append({"factor": "客户情绪沮丧", "severity": "critical", "score_impact": 25, "description": "客户表现出明显的不满和沮丧"})
        elif mood == 'negative':
            risk_score += 15
            risk_factors.append({"factor": "客户情绪消极", "severity": "high", "score_impact": 15, "description": "客户态度消极，需要关注"})

        # 检测因素3：投诉情况
        if d.get('complaint_details'):
            risk_score += 20
            risk_factors.append({"factor": "存在投诉记录", "severity": "high", "score_impact": 20, "description": "有明确的投诉内容需要处理"})

        # 检测因素4：满意度低分项
        low_sat_fields = []
        sat_checks = [
            ('satisfaction_product_quality', '产品质量'),
            ('satisfaction_service_respondiveness', '服务响应'),
            ('satisfaction_technical_support', '技术支持'),
        ]
        for field, label in sat_checks:
            val = d.get(field)
            if val is not None and val <= 4:
                low_sat_fields.append(label)
                risk_score += 5
        if low_sat_fields:
            risk_factors.append({
                "factor": "多维度满意度偏低",
                "severity": "medium",
                "score_impact": len(low_sat_fields) * 5,
                "description": f"以下维度得分较低: {', '.join(low_sat_fields)}"
            })

        # 检测因素5：竞争对手提及
        if d.get('competitive_mentioned'):
            risk_score += 10
            risk_factors.append({
                "factor": "提及竞争对手",
                "severity": "medium",
                "score_impact": 10,
                "description": f"客户提到了竞争对手: {d['competitive_mentioned']}"
            })

        # 综合评估
        overall_risk = "low" if risk_score < 25 else ("medium" if risk_score < 50 else ("high" if risk_score < 75 else "critical"))

        action_plan = []
        if overall_risk in ["high", "critical"]:
            action_plan.append({"priority": "紧急", "action": "24小时内安排管理层回访", "owner": "销售经理/客服总监"})
            action_plan.append({"priority": "紧急", "action": "制定专项整改方案", "owner": "项目负责人"})
        if overall_risk == "medium":
            action_plan.append({"priority": "高", "action": "一周内安排跟进回访", "owner": "客户经理"})
            action_plan.append({"priority": "中", "action": "分析并改进薄弱环节", "owner": "产品/服务团队"})

        return {
            "code": 200, "message": "success",
            "data": {
                "followup_id": item_id,
                "overall_risk_level": overall_risk,
                "risk_score": risk_score,
                "max_possible_score": 100,
                "risk_factors": sorted(risk_factors, key=lambda x: x['score_impact'], reverse=True),
                "action_plan": action_plan,
                "recommendation": {
                    "summary": "需立即关注" if overall_risk in ["high", "critical"] else ("建议加强关注" if overall_risk == "medium" else "当前风险可控"),
                    "next_review_date": (date.today() + timedelta(days=7)).strftime('%Y-%m-%d') if overall_risk != "low" else (date.today() + timedelta(days=30)).strftime('%Y-%m-%d')
                }
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== 专属功能：满意度雷达图数据 ==========

@router.get("/satisfaction-radar", response_model=dict)
def get_satisfaction_radar(
    customer_id: Optional[int] = Query(None),
    period: Optional[str] = Query("month"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取满意度雷达图数据 - 支持按客户和时间范围聚合"""
    try:
        base = db.query(FollowUpEnhanced)
        if current_user["role"] == "sales":
            base = base.filter(FollowUpEnhanced.follow_person == current_user["id"])
        if customer_id:
            base = base.filter(FollowUpEnhanced.customer_id == customer_id)
        if period:
            days = {"week": 7, "month": 30, "quarter": 90, "year": 365}
            base = base.filter(FollowUpEnhanced.create_time >= datetime.now() - timedelta(days=days.get(period, 30)))

        dimensions = [
            ('satisfaction_product_quality', '产品质量'),
            ('satisfaction_service_responsiveness', '服务响应速度'),
            ('satisfaction_technical_support', '技术支持'),
            ('satisfaction_value_for_money', '性价比'),
            ('satisfaction_overall_experience', '整体体验'),
            ('satisfaction_ease_of_use', '易用性'),
            ('satisfaction_documentation', '文档资料'),
            ('satisfaction_training_quality', '培训质量'),
        ]

        radar_data = []
        for field, label in dimensions:
            result = base.with_entities(
                func.avg(getattr(FollowUpEnhanced, field)).label('avg'),
                func.min(getattr(FollowUpEnhanced, field)).label('min'),
                func.max(getattr(FollowUpEnhanced, field)).label('max'),
                func.count(getattr(FollowUpEnhanced, field)).label('cnt')
            ).first()

            radar_data.append({
                "dimension": label,
                "average": round(float(result.avg or 0), 1),
                "min": float(result.min or 0),
                "max": float(result.max or 0),
                "sample_count": result.cnt or 0
            })

        # 计算整体满意度（加权平均）
        weights = [1.5, 1.3, 1.2, 1.1, 1.5, 1.0, 0.8, 0.9]
        weighted_sum = sum(r['average'] * w for r, w in zip(radar_data, weights))
        total_weight = sum(weights)
        overall_weighted_avg = round(weighted_sum / total_weight, 1) if total_weight > 0 else 0

        # 趋势数据（最近6次回访）
        recent_trends = base.order_by(desc(FollowUpEnhanced.create_time)).limit(6).all()
        trend_data = [{
            "date": i.create_time.strftime('%Y-%m-%d') if i.create_time else None,
            "overall": i.satisfaction_overall_experience,
            "nps": i.nps_score
        } for i in recent_trends]
        trend_data.reverse()

        return {
            "code": 200, "message": "success",
            "data": {
                "radar_chart": radar_data,
                "overall_weighted_average": overall_weighted_avg,
                "trend_last_6": trend_data,
                "benchmark_comparison": {
                    "industry_average": 7.0,
                    "top_performer": 8.5,
                    "your_average": overall_weighted_avg,
                    "gap_from_top": round(8.5 - overall_weighted_avg, 1)
                },
                "improvement_priorities": sorted(
                    [r for r in radar_data if r['average'] < 6.5],
                    key=lambda x: x['average']
                )[:3]
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
