from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from typing import Optional
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.security import get_current_user
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/customer-recommend", tags=["智能推荐"])


@router.get("/potential-customers", response_model=dict)
def recommend_potential_customers(
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    from app.models import Customer, Opportunity, Contract

    won_opportunities = db.query(Opportunity.id).filter(
        Opportunity.status == 1
    ).distinct().all()
    won_opportunity_ids = [o[0] for o in won_opportunities if o[0]]

    uncontacted_customers = db.query(Customer).outerjoin(
        Opportunity, Customer.id == Opportunity.customer_id
    ).filter(
        Opportunity.id == None,
        Customer.status == 1
    ).limit(limit).all()

    result = []
    for customer in uncontacted_customers:
        result.append({
            "customer_id": customer.id,
            "customer_name": customer.company_name,
            "reason": "未联系客户，有潜在需求",
            "priority": "high",
            "action": "创建商机"
        })

    if len(result) < limit and won_opportunity_ids:
        days_ago_180 = datetime.now() - timedelta(days=180)
        recent_customers = db.query(Customer).join(
            Contract, Customer.id == Contract.customer_id
        ).filter(
            Contract.create_time >= days_ago_180
        ).distinct().limit(limit * 2).all()

        for customer in recent_customers:
            if len(result) >= limit:
                break
            if not any(r["customer_id"] == customer.id for r in result):
                result.append({
                    "customer_id": customer.id,
                    "customer_name": customer.company_name,
                    "reason": "近期成交客户，可能有续费或增购需求",
                    "priority": "medium",
                    "action": "跟进回访"
                })

    logger.info(f"用户 {current_user.get('username')} 获取潜客推荐: {len(result)} 条")
    return {"code": 200, "message": "success", "data": result[:limit]}


@router.get("/next-actions", response_model=dict)
def recommend_next_actions(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    from app.models import Customer, Opportunity, Contract, Task

    actions = []

    overdue_tasks = db.query(Task).filter(
        Task.owner_id == current_user["id"],
        Task.due_date < func.now(),
        Task.status.in_([0, 1])
    ).limit(5).all()
    for task in overdue_tasks:
        actions.append({
            "type": "task",
            "id": task.id,
            "title": task.title,
            "priority": "high",
            "reason": "逾期任务需尽快处理",
            "due_date": str(task.due_date) if task.due_date else None
        })

    followup_due = db.query(Contract).filter(
        Contract.end_date <= datetime.now() + timedelta(days=30),
        Contract.end_date >= datetime.now()
    ).limit(3).all()
    for contract in followup_due:
        actions.append({
            "type": "contract_renewal",
            "id": contract.id,
            "title": f"合同即将到期: {contract.contract_name}",
            "priority": "high",
            "reason": "合同30天内到期，需准备续费",
            "due_date": str(contract.end_date) if contract.end_date else None
        })

    inactive_opportunities = db.query(Opportunity).filter(
        Opportunity.owner_id == current_user["id"],
        Opportunity.status == 0,
        Opportunity.update_time < datetime.now() - timedelta(days=7)
    ).limit(5).all()
    for opp in inactive_opportunities:
        actions.append({
            "type": "opportunity",
            "id": opp.id,
            "title": opp.name,
            "priority": "medium",
            "reason": "7天未跟进，需保持联系",
            "last_follow": str(opp.update_time) if opp.update_time else None
        })

    logger.info(f"用户 {current_user.get('username')} 获取行动建议: {len(actions)} 条")
    return {"code": 200, "message": "success", "data": actions}


@router.get("/similar-customers", response_model=dict)
def find_similar_customers(
    customer_id: Optional[int] = None,
    limit: int = 5,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    from app.models import Customer, Opportunity

    if not customer_id:
        raise HTTPException(status_code=400, detail="缺少参数: customer_id")

    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="客户不存在")

    opportunities = db.query(Opportunity).filter(
        Opportunity.customer_id == customer_id,
        Opportunity.status == 1
    ).all()

    if not opportunities:
        return {"code": 200, "message": "success", "data": []}

    similar_customers = db.query(Customer).join(
        Opportunity, Customer.id == Opportunity.customer_id
    ).filter(
        Opportunity.status == 1,
        Customer.id != customer_id,
        Customer.industry == customer.industry
    ).distinct().limit(limit).all()

    result = []
    for c in similar_customers:
        result.append({
            "customer_id": c.id,
            "customer_name": c.company_name,
            "similarity": "高",
            "reason": "同行业客户"
        })

    return {"code": 200, "message": "success", "data": result}


@router.get("/sales-tips", response_model=dict)
def get_sales_tips(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    from app.models import KnowledgeArticle

    tips = db.query(KnowledgeArticle).filter(
        KnowledgeArticle.article_type == "sales_tips",
        KnowledgeArticle.is_published == 1
    ).order_by(KnowledgeArticle.view_count.desc()).limit(5).all()

    return {
        "code": 200,
        "message": "success",
        "data": [{
            "id": t.id,
            "title": t.title,
            "summary": t.summary
        } for t in tips]
    }
