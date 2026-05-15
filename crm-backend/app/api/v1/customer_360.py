"""
客户360视图API
整合客户全貌信息
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
from typing import Optional

from app.core.database import get_db
from app.core.security import get_current_user

router = APIRouter(prefix="/api/customer-360", tags=["客户360视图"])


@router.get("/{customer_id}", summary="获取客户360视图")
async def get_customer_360(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取客户360视图 - 整合客户全貌信息"""
    from app.models import Customer, Contract, FollowUp, Opportunity, Quotation
    from app.models import Reminder
    from app.models.enhanced_models import CustomerHealthScore, ChurnAnalysis
    from sqlalchemy import func

    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        return {"code": 404, "message": "客户不存在", "data": None}

    if current_user["role"] == "sales" and customer.owner_id != current_user["id"]:
        return {"code": 403, "message": "无权限访问", "data": None}

    contracts = db.query(Contract).filter(
        Contract.customer_id == customer_id
    ).order_by(desc(Contract.create_time)).all()

    followups = db.query(FollowUp).filter(
        FollowUp.customer_id == customer_id
    ).order_by(desc(FollowUp.follow_time)).limit(10).all()

    opportunities = db.query(Opportunity).filter(
        Opportunity.customer_id == customer_id
    ).order_by(desc(Opportunity.create_time)).all()

    quotations = db.query(Quotation).filter(
        Quotation.customer_id == customer_id
    ).order_by(desc(Quotation.create_time)).limit(10).all()

    follow_records = db.query(FollowUp).filter(
        FollowUp.customer_id == customer_id
    ).order_by(desc(FollowUp.follow_time)).limit(20).all()

    reminders = db.query(Reminder).filter(
        Reminder.related_id == customer_id,
        Reminder.related_type == "customer"
    ).order_by(desc(Reminder.reminder_time)).limit(10).all()

    health_score = db.query(CustomerHealthScore).filter(
        CustomerHealthScore.customer_id == customer_id
    ).first()

    churn_analysis = db.query(ChurnAnalysis).filter(
        ChurnAnalysis.customer_id == customer_id
    ).first()

    total_contract_amount = sum(float(c.total_amount or 0) for c in contracts)
    total_paid_amount = sum(float(c.paid_amount or 0) for c in contracts)
    contract_count = len(contracts)
    active_contracts = len([c for c in contracts if c.status == 1])

    last_followup = db.query(FollowUp).filter(
        FollowUp.customer_id == customer_id,
        FollowUp.status == 1
    ).order_by(desc(FollowUp.follow_time)).first()

    days_since_follow = None
    if customer.last_follow_time:
        from datetime import datetime
        days_since_follow = (datetime.now() - customer.last_follow_time).days

    timeline = []

    for contract in contracts[:5]:
        timeline.append({
            "type": "contract",
            "title": f"签订合同：{contract.contract_name or contract.contract_no}",
            "date": contract.create_time.strftime("%Y-%m-%d") if contract.create_time else "",
            "amount": float(contract.total_amount or 0),
            "status": contract.status
        })

    for followup in followups[:5]:
        timeline.append({
            "type": "followup",
            "title": f"回访：{followup.follow_type}",
            "date": followup.follow_time.strftime("%Y-%m-%d %H:%M") if followup.follow_time else "",
            "content": followup.content,
            "status": followup.status
        })

    for record in follow_records[:10]:
        timeline.append({
            "type": "follow_record",
            "title": f"跟进记录：{record.follow_type}",
            "date": record.follow_time.strftime("%Y-%m-%d %H:%M") if record.follow_time else "",
            "content": record.content,
            "status": record.status
        })

    for quotation in quotations[:5]:
        timeline.append({
            "type": "quotation",
            "title": f"报价：{quotation.quotation_title or quotation.quotation_no}",
            "date": quotation.create_time.strftime("%Y-%m-%d") if quotation.create_time else "",
            "amount": float(quotation.final_amount or quotation.total_amount or 0),
            "status": quotation.status
        })

    timeline.sort(key=lambda x: x["date"] or "", reverse=True)
    timeline = timeline[:20]

    response_data = {
        "customer": {
            "id": customer.id,
            "company_name": customer.company_name,
            "phone": customer.phone,
            "legal_person": customer.legal_person,
            "level": customer.level,
            "industry": customer.industry,
            "province": customer.province,
            "city": customer.city,
            "address": customer.address,
            "source": customer.source,
            "owner_id": customer.owner_id,
            "store_name": customer.store_name,
            "is_chain": customer.is_chain,
            "last_follow_time": customer.last_follow_time.strftime("%Y-%m-%d") if customer.last_follow_time else None,
            "create_time": customer.create_time.strftime("%Y-%m-%d") if customer.create_time else None,
            "days_since_follow": days_since_follow
        },
        "statistics": {
            "total_contract_amount": total_contract_amount,
            "total_paid_amount": total_paid_amount,
            "unpaid_amount": total_contract_amount - total_paid_amount,
            "payment_rate": round(total_paid_amount / total_contract_amount * 100, 1) if total_contract_amount > 0 else 0,
            "contract_count": contract_count,
            "active_contracts": active_contracts,
            "opportunity_count": len(opportunities),
            "quotation_count": len(quotations),
            "followup_count": len(followups),
            "last_followup_date": last_followup.follow_time.strftime("%Y-%m-%d") if last_followup and last_followup.follow_time else None
        },
        "contracts": [
            {
                "id": c.id,
                "contract_no": c.contract_no,
                "contract_name": c.contract_name,
                "total_amount": float(c.total_amount or 0),
                "paid_amount": float(c.paid_amount or 0),
                "status": c.status,
                "status_text": ["草稿", "执行中", "已完成", "已终止"][c.status] if c.status else "未知",
                "start_date": c.start_date.strftime("%Y-%m-%d") if c.start_date else None,
                "end_date": c.end_date.strftime("%Y-%m-%d") if c.end_date else None,
                "create_time": c.create_time.strftime("%Y-%m-%d") if c.create_time else None
            }
            for c in contracts
        ],
        "opportunities": [
            {
                "id": o.id,
                "name": o.name,
                "amount": float(o.amount or 0),
                "stage": o.stage,
                "probability": o.probability,
                "status": o.status,
                "status_text": ["跟进中", "已成交", "已失败", "已搁置"][o.status] if o.status else "未知",
                "expected_close_date": o.expected_close_date.strftime("%Y-%m-%d") if o.expected_close_date else None,
                "create_time": o.create_time.strftime("%Y-%m-%d") if o.create_time else None
            }
            for o in opportunities
        ],
        "recent_followups": [
            {
                "id": f.id,
                "follow_type": f.follow_type,
                "follow_time": f.follow_time.strftime("%Y-%m-%d %H:%M") if f.follow_time else None,
                "content": f.content,
                "status": f.status,
                "status_text": ["待回访", "已回访", "已取消"][f.status] if f.status else "待回访"
            }
            for f in followups[:5]
        ],
        "recent_quotations": [
            {
                "id": q.id,
                "quotation_no": q.quotation_no,
                "quotation_title": q.quotation_title,
                "total_amount": float(q.total_amount or 0),
                "final_amount": float(q.final_amount or 0),
                "status": q.status,
                "status_text": ["草稿", "已发送", "已接受", "已拒绝"][q.status] if q.status else "草稿",
                "create_time": q.create_time.strftime("%Y-%m-%d") if q.create_time else None
            }
            for q in quotations[:5]
        ],
        "health_score": {
            "overall": health_score.overall_score if health_score else None,
            "engagement": health_score.engagement_score if health_score else None,
            "satisfaction": health_score.payment_health_score if health_score else None,
            "grade": health_score.health_grade if health_score else None,
            "score_date": health_score.last_calculated.strftime("%Y-%m-%d") if health_score and health_score.last_calculated else None
        } if health_score else None,
        "churn_risk": {
            "risk_level": churn_analysis.churn_risk_level if churn_analysis else None,
            "churn_probability": churn_analysis.renewal_likelihood if churn_analysis else None,
            "risk_signals": churn_analysis.risk_factors if churn_analysis else None
        } if churn_analysis else None,
        "timeline": timeline,
        "statistics_summary": {
            "customer_value": _get_customer_value_label(total_contract_amount),
            "engagement_level": _get_engagement_label(days_since_follow) if days_since_follow else "未知",
            "payment_behavior": _get_payment_behavior_label(total_contract_amount, total_paid_amount) if total_contract_amount > 0 else "暂无交易"
        }
    }

    return {
        "code": 200,
        "message": "success",
        "data": response_data
    }


def _get_customer_value_label(amount):
    if amount >= 1000000:
        return "高价值客户"
    elif amount >= 100000:
        return "中价值客户"
    elif amount > 0:
        return "低价值客户"
    else:
        return "潜在客户"


def _get_engagement_label(days):
    if days is None:
        return "未知"
    elif days <= 7:
        return "活跃"
    elif days <= 30:
        return "一般"
    elif days <= 60:
        return "较少互动"
    else:
        return "沉默"


def _get_payment_behavior_label(total, paid):
    if total == 0:
        return "暂无交易"
    rate = paid / total if total > 0 else 0
    if rate >= 1:
        return "优秀"
    elif rate >= 0.8:
        return "良好"
    elif rate >= 0.5:
        return "一般"
    else:
        return "较差"
