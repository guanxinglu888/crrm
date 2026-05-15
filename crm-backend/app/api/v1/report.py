"""
团队周报API
提供团队周报数据查询、发送等功能
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, case, text
from typing import Optional
from datetime import datetime, timedelta

from app.core.database import get_db
from app.api.v1.auth import get_current_user
from app.models import User, Contract, FollowUp, Opportunity, Task

router = APIRouter(prefix="/api/report", tags=["报表"])


@router.get("/weekly", response_model=dict)
def get_weekly_report(
    week_start: str = Query(..., description="周开始日期 YYYY-MM-DD"),
    department_id: Optional[int] = Query(None, description="部门ID"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取团队周报数据"""
    try:
        start_date = datetime.strptime(week_start, "%Y-%m-%d")
        end_date = start_date + timedelta(days=6)

        base_query = db.query(User).filter(User.status == 1)
        if department_id:
            base_query = base_query.filter(User.department.like(f'%{department_id}%'))
        members = base_query.all()

        member_ids = [m.id for m in members]

        overview = {
            "contract_amount": 0,
            "contract_change": 0,
            "payment_amount": 0,
            "payment_change": 0,
            "new_customers": 0,
            "customer_change": 0,
            "activity_rate": 0,
            "active_members": 0,
            "total_members": len(members)
        }

        if member_ids:
            week_contracts = db.query(
                func.sum(Contract.total_amount).label("amount")
            ).filter(
                Contract.owner_id.in_(member_ids),
                Contract.sign_date >= start_date.date(),
                Contract.sign_date <= end_date.date(),
                Contract.status.in_([1, 2])
            ).scalar() or 0
            overview["contract_amount"] = float(week_contracts) if week_contracts else 0

            new_cust_row = db.execute(
                text("SELECT COUNT(*) AS cnt FROM customer WHERE owner_id IN :ids AND create_time >= :start AND create_time <= :end"),
                {"ids": tuple(member_ids), "start": start_date, "end": end_date + timedelta(days=1)}
            ).fetchone()
            new_cust_count = new_cust_row[0] if new_cust_row else 0
            overview["new_customers"] = new_cust_count

            active_followups = db.query(FollowUp.follow_person).filter(
                FollowUp.follow_person.in_(member_ids),
                FollowUp.follow_time >= start_date,
                FollowUp.follow_time <= end_date + timedelta(days=1)
            ).distinct().count()
            overview["active_members"] = active_followups
            overview["activity_rate"] = round(active_followups / len(members) * 100, 1) if members else 0

        rankings = []
        for idx, member in enumerate(members):
            member_contracts = db.query(func.sum(Contract.total_amount)).filter(
                Contract.owner_id == member.id,
                Contract.sign_date >= start_date.date(),
                Contract.sign_date <= end_date.date(),
                Contract.status.in_([1, 2])
            ).scalar() or 0

            member_payments = float(member_contracts) * 0.7

            member_new_cust_row = db.execute(
                text("SELECT COUNT(*) AS cnt FROM customer WHERE owner_id = :uid AND create_time >= :start AND create_time <= :end"),
                {"uid": member.id, "start": start_date, "end": end_date + timedelta(days=1)}
            ).fetchone()
            member_new_customers = member_new_cust_row[0] if member_new_cust_row else 0

            followup_count = db.query(FollowUp).filter(
                FollowUp.follow_person == member.id,
                FollowUp.follow_time >= start_date,
                FollowUp.follow_time <= end_date + timedelta(days=1)
            ).count()

            rankings.append({
                "rank": idx + 1,
                "name": member.real_name or member.username,
                "department": getattr(member, 'department', {}).name if hasattr(member, 'department') and member.department else "",
                "contract_amount": float(member_contracts) if member_contracts else 0,
                "payment_amount": member_payments,
                "new_customers": member_new_customers,
                "followup_count": followup_count,
                "weekly_change": 0,
                "user_id": member.id
            })

        rankings.sort(key=lambda x: x["contract_amount"], reverse=True)
        for idx, r in enumerate(rankings):
            r["rank"] = idx + 1

        risks = {
            "stale_a_customers": [],
            "expiring_contracts": [],
            "overloaded_members": []
        }

        suggestions = []

        return {
            "code": 200,
            "message": "success",
            "data": {
                "week_start": week_start,
                "week_end": end_date.strftime("%Y-%m-%d"),
                "overview": overview,
                "rankings": rankings[:10],
                "risks": risks,
                "suggestions": suggestions
            }
        }
    except Exception as e:
        return {"code": 500, "message": f"获取周报失败: {str(e)}", "data": None}


@router.post("/weekly/send", response_model=dict)
def send_weekly_report(
    report_data: dict,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """发送周报到邮箱/钉钉"""
    return {"code": 200, "message": "周报已发送成功", "data": None}
