from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, desc
from typing import Optional
from datetime import datetime, timedelta, date

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import Renewal, Contract, Customer
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/renewal-alert", tags=["续费预警"])


@router.get("/upcoming", response_model=dict)
def get_upcoming_renewals(
    days: int = 90,
    page: int = 1,
    size: int = 20,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """即将到期续费列表"""
    now = date.today()
    deadline = now + timedelta(days=days)
    
    query = db.query(Renewal).filter(
        and_(
            Renewal.renewal_end_date >= now,
            Renewal.renewal_end_date <= deadline,
            Renewal.status.in_([0, 1])
        )
    ).order_by(Renewal.renewal_end_date)
    
    total = query.count()
    items = query.offset((page-1)*size).limit(size).all()
    
    result_list = []
    for item in items:
        days_left = (item.renewal_end_date - now).days if item.renewal_end_date else None
        
        urgency = "normal"
        if days_left is not None:
            if days_left <= 7:
                urgency = "urgent"
            elif days_left <= 30:
                urgency = "warning"
        
        contract_info = None
        customer_name_str = ""
        
        if item.contract_id:
            contract_info = db.query(Contract).filter(Contract.id == item.contract_id).first()
            if contract_info:
                customer_name_str = getattr(contract_info, 'customer_name', '') or ''
        
        if item.customer_id and not customer_name_str:
            cust = db.query(Customer).filter(Customer.id == item.customer_id).first()
            if cust:
                customer_name_str = cust.company_name or cust.contact_name or ""
        
        status_map = {0: 'pending', 1: 'negotiating', 2: 'completed', 3: 'lost'}
        
        result_list.append({
            "id": item.id,
            "customer_name": customer_name_str,
            "contract_no": item.renewal_contract_no or "",
            "due_date": str(item.renewal_end_date) if item.renewal_end_date else "",
            "amount": float(item.renewal_amount) if item.renewal_amount else 0,
            "status": status_map.get(item.status, 'pending'),
            "days_left": days_left,
            "urgency": urgency,
            "renewal_type": "normal",
            "contact_person": "",
            "contact_phone": ""
        })
    
    stats = {
        "urgent": len([r for r in result_list if r["urgency"] == "urgent"]),
        "warning": len([r for r in result_list if r["urgency"] == "warning"]),
        "normal": len([r for r in result_list if r["urgency"] == "normal"]),
        "total": total
    }
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "items": result_list,
            "total": total,
            "stats": stats,
            "page": page,
            "size": size
        }
    }


@router.get("/stats", response_model=dict)
def get_renewal_stats(
    year: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """续费统计概览"""
    now = datetime.now()
    current_year = year or now.year
    
    start_of_year = datetime(current_year, 1, 1)
    
    total_renewals = db.query(Renewal).count()
    
    completed_renewals = db.query(Renewal).filter(
        Renewal.status == 2
    ).count()
    
    pending_renewals = db.query(Renewal).filter(
        Renewal.status.in_([0, 1])
    ).count()
    
    lost_renewals = db.query(Renewal).filter(
        Renewal.status == 3
    ).count()
    
    renewal_rate = 0
    if (completed_renewals + lost_renewals) > 0:
        renewal_rate = round((completed_renewals / (completed_renewals + lost_renewals)) * 100, 1)
    
    total_amount_result = db.query(func.coalesce(func.sum(Renewal.renewal_amount), 0)).filter(
        Renewal.status == 2
    ).scalar() or 0
    
    upcoming_30 = db.query(Renewal).filter(
        and_(
            Renewal.renewal_end_date <= (date.today() + timedelta(days=30)),
            Renewal.renewal_end_date >= date.today(),
            Renewal.status.in_([0, 1])
        )
    ).count()
    
    upcoming_90 = db.query(Renewal).filter(
        and_(
            Renewal.renewal_end_date <= (date.today() + timedelta(days=90)),
            Renewal.renewal_end_date >= date.today(),
            Renewal.status.in_([0, 1])
        )
    ).count()
    
    by_month = []
    for m in range(1, 13):
        month_start = date(current_year, m, 1)
        if m < 12:
            month_end = date(current_year, m+1, 1) - timedelta(days=1)
        else:
            month_end = date(current_year+1, 1, 1) - timedelta(days=1)
        
        month_completed = db.query(Renewal).filter(
            and_(
                Renewal.renewal_end_date >= month_start,
                Renewal.renewal_end_date <= month_end,
                Renewal.status == 2
            )
        ).count()
        
        month_amount = db.query(func.coalesce(func.sum(Renewal.renewal_amount), 0)).filter(
            and_(
                Renewal.renewal_end_date >= month_start,
                Renewal.renewal_end_date <= month_end,
                Renewal.status == 2
            )
        ).scalar() or 0
        
        by_month.append({
            "month": f"{current_year}-{m:02d}",
            "count": month_completed,
            "amount": float(month_amount)
        })
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "year": current_year,
            "total": total_renewals,
            "completed": completed_renewals,
            "pending": pending_renewals,
            "lost": lost_renewals,
            "renewal_rate": renewal_rate,
            "total_amount": float(total_amount_result),
            "upcoming_30_days": upcoming_30,
            "upcoming_90_days": upcoming_90,
            "by_month": by_month
        }
    }


@router.get("/at-risk", response_model=dict)
def get_at_risk_customers(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """高风险流失客户列表"""
    now = datetime.now()
    
    no_followup_60days = db.query(Customer.id, Customer.company_name, Customer.update_time).filter(
        Customer.update_time < (now - timedelta(days=60))
    ).limit(20).all()
    
    expiring_contracts = db.query(Contract).filter(
        and_(
            Contract.end_date != None,
            Contract.end_date <= (now.date() + timedelta(days=30)),
            Contract.end_date >= now.date(),
            Contract.status == 'active'
        )
    ).all()
    
    at_risk = []
    
    for c_id, c_name, c_update in no_followup_60days:
        at_risk.append({
            "id": c_id,
            "company_name": c_name or "未命名客户",
            "risk_type": "long_silent",
            "risk_label": "长期未跟进",
            "last_contact": c_update.strftime("%Y-%m-%d") if c_update else "未知",
            "days_since_contact": (now - c_update).days if c_update else 999
        })
    
    for contract in expiring_contracts:
        days_left = (contract.end_date - now.date()).days if contract.end_date else 0
        at_risk.append({
            "id": contract.customer_id,
            "company_name": getattr(contract, 'customer_name', '') or "合同客户",
            "risk_type": "contract_expiring",
            "risk_label": f"合同即将到期({days_left}天)",
            "last_contact": "-",
            "days_since_contact": -days_left
        })
    
    at_risk.sort(key=lambda x: abs(x.get("days_since_contact", 999)))
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "total_count": len(at_risk),
            "items": at_risk[:20]
        }
    }
