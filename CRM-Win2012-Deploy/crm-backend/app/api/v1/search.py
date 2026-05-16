from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional
from sqlalchemy import or_, func

from app.core.database import get_db
from app.core.security import get_current_user

router = APIRouter(prefix="/api/search", tags=["全局搜索"])


@router.get("/", response_model=dict)
def global_search(
    keyword: str,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """全局搜索 - 搜索客户、商机、合同"""
    from app.models import Customer, Opportunity, Contract

    if not keyword or len(keyword.strip()) < 1:
        return {"code": 200, "message": "success", "data": []}

    escaped = keyword.replace('%', '\\%').replace('_', '\\_')
    user_id = current_user["id"]
    is_sales = current_user["role"] == "sales"

    results = []

    # 1. 搜索客户
    customer_query = db.query(Customer).filter(
        or_(
            Customer.company_name.like(f"%{escaped}%", escape='\\'),
            Customer.phone.like(f"%{escaped}%", escape='\\'),
            Customer.contact_person.like(f"%{escaped}%", escape='\\'),
            Customer.credit_code.like(f"%{escaped}%", escape='\\')
        ),
        Customer.status == 1
    )
    if is_sales:
        customer_query = customer_query.filter(Customer.owner_id == user_id)

    customers = customer_query.limit(limit).all()
    for c in customers:
        results.append({
            "type": "customer",
            "type_label": "客户",
            "id": c.id,
            "title": c.company_name,
            "subtitle": f"{c.industry or '-'} | {c.phone or '-'} | {c.level or '-'}级",
            "url": f"/customer/{c.id}"
        })

    # 2. 搜索商机
    opp_query = db.query(Opportunity).filter(
        or_(
            Opportunity.name.like(f"%{escaped}%", escape='\\'),
            Opportunity.product_info.like(f"%{escaped}%", escape='\\')
        )
    )
    if is_sales:
        opp_query = opp_query.filter(Opportunity.owner_id == user_id)

    opps = opp_query.limit(limit).all()
    for o in opps:
        customer = db.query(Customer).filter(Customer.id == o.customer_id).first()
        results.append({
            "type": "opportunity",
            "type_label": "商机",
            "id": o.id,
            "title": o.name,
            "subtitle": f"{customer.company_name if customer else '-'} | {o.stage or '-'} | ¥{o.amount or 0}",
            "url": "/opportunity"
        })

    # 3. 搜索合同
    contract_query = db.query(Contract).filter(
        or_(
            Contract.contract_name.like(f"%{escaped}%", escape='\\'),
            Contract.contract_no.like(f"%{escaped}%", escape='\\')
        )
    )
    if is_sales:
        contract_query = contract_query.filter(Contract.owner_id == user_id)

    contracts = contract_query.limit(limit).all()
    for ct in contracts:
        customer = db.query(Customer).filter(Customer.id == ct.customer_id).first()
        results.append({
            "type": "contract",
            "type_label": "合同",
            "id": ct.id,
            "title": ct.contract_name,
            "subtitle": f"{customer.company_name if customer else '-'} | {ct.contract_no or '-'} | ¥{ct.total_amount or 0}",
            "url": "/contract"
        })

    return {"code": 200, "message": "success", "data": results[:limit]}
