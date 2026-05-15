"""
仪表盘数据API
增强统计图表数据
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from datetime import datetime, timedelta
from typing import Optional

from app.core.database import get_db
from app.core.security import get_current_user

router = APIRouter(prefix="/api/dashboard", tags=["仪表盘增强"])


@router.get("/charts", summary="获取图表数据")
async def get_chart_data(
    months: int = Query(6, description="查询月数"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取图表数据"""
    from app.models import Contract, Customer, Opportunity, Reminder, FollowUp

    user_filter = []
    if current_user["role"] == "sales":
        user_filter = [Contract.owner_id == current_user["id"]]

    now = datetime.now()
    month_labels = []
    contract_data = []
    customer_data = []
    payment_data = []

    for i in range(months - 1, -1, -1):
        target_month = now.month - i
        target_year = now.year
        while target_month <= 0:
            target_month += 12
            target_year -= 1

        month_labels.append(f"{target_year}年{target_month}月")

        contract_query = db.query(func.count(Contract.id), func.sum(Contract.total_amount)).filter(
            extract('year', Contract.create_time) == target_year,
            extract('month', Contract.create_time) == target_month
        )
        if user_filter:
            contract_query = contract_query.filter(*user_filter)

        contract_result = contract_query.first()
        contract_data.append({
            "count": contract_result[0] or 0,
            "amount": float(contract_result[1] or 0)
        })

        customer_query = db.query(func.count(Customer.id)).filter(
            extract('year', Customer.create_time) == target_year,
            extract('month', Customer.create_time) == target_month
        )
        if current_user["role"] == "sales":
            customer_query = customer_query.filter(Customer.owner_id == current_user["id"])
        customer_data.append(customer_query.scalar() or 0)

    funnel_data = _get_funnel_data(db, current_user)

    opportunity_stages = _get_opportunity_stages(db, current_user)

    return {
        "code": 200,
        "message": "success",
        "data": {
            "monthly_trend": {
                "labels": month_labels,
                "contracts": contract_data,
                "customers": customer_data
            },
            "funnel": funnel_data,
            "opportunity_stages": opportunity_stages
        }
    }


def _get_funnel_data(db, current_user):
    """获取销售漏斗数据"""
    from app.models import Lead, Opportunity, Contract

    total_leads = db.query(func.count(Lead.id))
    if current_user["role"] == "sales":
        total_leads = total_leads.filter(Lead.owner_id == current_user["id"])
    total_leads = total_leads.scalar() or 0

    total_opps = db.query(func.count(Opportunity.id))
    if current_user["role"] == "sales":
        total_opps = total_opps.filter(Opportunity.owner_id == current_user["id"])
    total_opps = total_opps.scalar() or 0

    won_opps = db.query(func.count(Opportunity.id)).filter(Opportunity.status == 1)
    if current_user["role"] == "sales":
        won_opps = won_opps.filter(Opportunity.owner_id == current_user["id"])
    won_opps = won_opps.scalar() or 0

    total_contracts = db.query(func.count(Contract.id))
    if current_user["role"] == "sales":
        total_contracts = total_contracts.filter(Contract.owner_id == current_user["id"])
    total_contracts = total_contracts.scalar() or 0

    return {
        "leads": {"value": total_leads, "label": "线索"},
        "opportunities": {"value": total_opps, "label": "商机"},
        "won": {"value": won_opps, "label": "已成交"},
        "contracts": {"value": total_contracts, "label": "合同"}
    }


def _get_opportunity_stages(db, current_user):
    """获取商机阶段分布"""
    from app.models import Opportunity

    query = db.query(
        Opportunity.stage,
        func.count(Opportunity.id).label('count'),
        func.sum(Opportunity.amount).label('amount')
    ).filter(Opportunity.status == 0)

    if current_user["role"] == "sales":
        query = query.filter(Opportunity.owner_id == current_user["id"])

    results = query.group_by(Opportunity.stage).all()

    stages = ["初步接触", "需求确认", "方案报价", "商务谈判", "合同审核"]
    stage_data = []

    for stage in stages:
        stage_result = next((r for r in results if r[0] == stage), None)
        if stage_result:
            stage_data.append({
                "stage": stage,
                "count": stage_result[1] or 0,
                "amount": float(stage_result[2] or 0)
            })
        else:
            stage_data.append({
                "stage": stage,
                "count": 0,
                "amount": 0
            })

    return stage_data


@router.get("/quick-stats", summary="获取快速统计数据")
async def get_quick_stats(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取快速统计数据"""
    from app.models import Reminder, FollowUp, ContractPaymentPlan, Contract

    now = datetime.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1)

    reminder_query = db.query(func.count(Reminder.id)).filter(
        Reminder.owner_id == current_user["id"],
        Reminder.status == 0,
        Reminder.reminder_time <= today_end
    )
    today_reminders = reminder_query.scalar() or 0

    followup_query = db.query(func.count(FollowUp.id)).filter(
        FollowUp.follow_person == current_user["id"],
        FollowUp.status == 0,
        FollowUp.follow_time <= today_end
    )
    today_followups = followup_query.scalar() or 0

    overdue_payments = db.query(func.count(ContractPaymentPlan.id)).filter(
        ContractPaymentPlan.status == 2
    ).scalar() or 0

    contract_ending = db.query(func.count(ContractPaymentPlan.id)).filter(
        ContractPaymentPlan.status == 0,
        ContractPaymentPlan.plan_date <= today_end + timedelta(days=7)
    ).scalar() or 0

    return {
        "code": 200,
        "message": "success",
        "data": {
            "today_reminders": today_reminders,
            "today_followups": today_followups,
            "overdue_payments": overdue_payments,
            "contract_ending_soon": contract_ending,
            "total_pending": today_reminders + today_followups
        }
    }
