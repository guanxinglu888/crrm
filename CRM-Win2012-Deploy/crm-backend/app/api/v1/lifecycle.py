from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import func, case, and_, desc
from typing import Optional
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import Customer, Lead, Opportunity, Contract, FollowUp
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/lifecycle", tags=["客户生命周期"])


@router.get("/stats", response_model=dict)
def get_lifecycle_stats(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """客户生命周期统计（漏斗数据）"""
    
    now = datetime.now()
    month_start = now.replace(day=1, hour=0, minute=0, second=0)
    
    total_customers = db.query(Customer).count()
    
    new_leads_this_month = db.query(Lead).filter(
        Lead.create_time >= month_start
    ).count()
    
    opportunities_count = db.query(Opportunity).filter(
        Opportunity.status.in_(['initial', 'following', 'quotation', 'negotiating'])
    ).count()
    
    contracts_this_month = db.query(Contract).filter(
        Contract.create_time >= month_start,
        Contract.status == 'active'
    ).count()
    
    active_contracts = db.query(Contract).filter(
        Contract.status == 'active'
    ).count()
    
    followups_this_month = db.query(FollowUp).filter(
        FollowUp.follow_time >= month_start
    ).count()
    
    sea_customers = db.query(func.count(func.distinct(Customer.id))).filter(
        Customer.status == 'sea'
    )
    
    conversion_rate = 0
    if new_leads_this_month > 0:
        conversion_rate = round((opportunities_count / new_leads_this_month) * 100, 2)
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "funnel": {
                "total_customers": total_customers,
                "new_leads_this_month": new_leads_this_month,
                "active_opportunities": opportunities_count,
                "contracts_this_month": contracts_this_month,
                "active_contracts": active_contracts,
                "followups_this_month": followups_this_month
            },
            "metrics": {
                "conversion_rate": conversion_rate,
                "avg_deal_size": 0,
                "sales_cycle_days": 0,
                "win_rate": 0
            },
            "by_stage": {
                "lead": {"count": new_leads_this_month, "label": "线索"},
                "opportunity": {"count": opportunities_count, "label": "商机"},
                "quotation": {"count": db.query(Opportunity).filter(Opportunity.status == 'quotation').count(), "label": "报价"},
                "negotiation": {"count": db.query(Opportunity).filter(Opportunity.status == 'negotiating').count(), "label": "谈判"},
                "won": {"count": db.query(Contract).filter(Contract.status == 'active').count(), "label": "成交"},
                "lost": {"count": db.query(Opportunity).filter(Opportunity.status == 'lost').count(), "label": "流失"}
            }
        }
    }


@router.get("/customer/{customer_id}/timeline", response_model=dict)
def get_customer_timeline(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取客户完整时间线"""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="客户不存在")
    
    timeline = []
    
    leads = db.query(Lead).filter(Lead.customer_id == customer_id).order_by(desc(Lead.create_time)).limit(5).all()
    for lead in leads:
        timeline.append({
            "type": "lead",
            "title": f"创建线索: {lead.company_name or lead.contact_name}",
            "time": lead.create_time.strftime("%Y-%m-%d %H:%M") if lead.create_time else "",
            "icon": "Opportunity"
        })
    
    opps = db.query(Opportunity).filter(Opportunity.customer_id == customer_id).order_by(desc(Opportunity.create_time)).limit(5).all()
    for opp in opps:
        status_map = {'initial': '初始', 'following': '跟进中', 'quotation': '报价', 'negotiating': '谈判', 'won': '赢单', 'lost': '输单'}
        timeline.append({
            "type": "opportunity",
            "title": f"商机: {opp.title} ({status_map.get(opp.status, opp.status)})",
            "time": opp.create_time.strftime("%Y-%m-%d %H:%M") if opp.create_time else "",
            "icon": "TrendCharts"
        })
    
    contracts = db.query(Contract).filter(Contract.customer_id == customer_id).order_by(desc(Contract.create_time)).limit(5).all()
    for contract in contracts:
        timeline.append({
            "type": "contract",
            "title": f"合同: ¥{contract.amount or 0:,.0f}",
            "time": contract.create_time.strftime("%Y-%m-%d %H:%M") if contract.create_time else "",
            "icon": "Document"
        })
    
    followups = db.query(FollowUp).filter(FollowUp.customer_id == customer_id).order_by(desc(FollowUp.follow_time)).limit(5).all()
    for fu in followups:
        timeline.append({
            "type": "followup",
            "title": f"回访: {fu.content[:30] if fu.content else ''}...",
            "time": fu.follow_time.strftime("%Y-%m-%d %H:%M") if fu.follow_time else "",
            "icon": "ChatLineSquare"
        })
    
    timeline.sort(key=lambda x: x['time'], reverse=True)
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "customer_name": customer.company_name or customer.contact_name,
            "timeline": timeline[:20]
        }
    }


@router.get("/health-scores", response_model=dict)
def get_customer_health_scores(
    page: int = 1,
    size: int = 20,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """客户健康度评分列表"""
    customers = db.query(Customer).order_by(desc(Customer.update_time)).offset((page-1)*size).limit(size).all()
    
    results = []
    for c in customers:
        score = 80
        
        opp_count = db.query(Opportunity).filter(Opportunity.customer_id == c.id).count()
        if opp_count > 0:
            score += min(opp_count * 2, 10)
        
        recent_followup = db.query(FollowUp).filter(
            FollowUp.customer_id == c.id,
            FollowUp.follow_time >= (datetime.now() - timedelta(days=30))
        ).count()
        
        if recent_followup > 0:
            score += min(recent_followup * 3, 10)
        else:
            score -= 20
        
        contract_active = db.query(Contract).filter(
            Contract.customer_id == c.id,
            Contract.status == 'active'
        ).count()
        
        if contract_active > 0:
            score += 15
        
        score = max(0, min(100, score))
        
        if score >= 80:
            grade = "A"
            health = "健康"
        elif score >= 60:
            grade = "B"
            health = "亚健康"
        elif score >= 40:
            grade = "C"
            health = "需关注"
        else:
            grade = "D"
            health = "高风险"
        
        results.append({
            "id": c.id,
            "company_name": c.company_name or c.contact_name,
            "score": score,
            "grade": grade,
            "health": health,
            "last_contact": c.update_time.strftime("%Y-%m-%d") if c.update_time else ""
        })
    
    total = db.query(Customer).count()
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "items": results,
            "total": total,
            "page": page,
            "size": size
        }
    }
