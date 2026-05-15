from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import date, datetime, timedelta
from decimal import Decimal

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import Renewal, Contract, Customer
from sqlalchemy import func, or_

router = APIRouter(prefix="/api/renewal", tags=["续费管理"])


def _check_renewal_owner(renewal, current_user):
    if current_user["role"] not in ["admin", "sales_manager"] and renewal.owner_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="权限不足，只能操作自己的续费记录")


@router.get("/", response_model=dict)
@router.get("/list", response_model=dict)
def get_renewal_list(
    page: int = 1,
    size: int = 20,
    keyword: Optional[str] = None,
    status: Optional[int] = None,
    customer_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    query = db.query(Renewal)
    if keyword:
        escaped = keyword.replace('%', '\\%').replace('_', '\\_')
        query = query.filter(or_(
            Renewal.renewal_contract_no.like(f"%{escaped}%", escape='\\'),
            Renewal.remark.like(f"%{escaped}%", escape='\\')
        ))
    if status is not None:
        query = query.filter(Renewal.status == status)
    if customer_id:
        query = query.filter(Renewal.customer_id == customer_id)
    if current_user["role"] == "sales":
        query = query.filter(Renewal.owner_id == current_user["id"])
    total = query.count()
    items = query.order_by(Renewal.create_time.desc()).offset((page - 1) * size).limit(size).all()
    return {
        "code": 200,
        "message": "success",
        "data": {
            "total": total,
            "page": page,
            "size": size,
            "items": [item.to_dict() for item in items]
        }
    }


@router.get("/stats", response_model=dict)
def get_renewal_stats(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    query = db.query(Renewal)
    if current_user["role"] == "sales":
        query = query.filter(Renewal.owner_id == current_user["id"])

    total = query.count()
    pending = query.filter(Renewal.status == 0).count()
    processing = query.filter(Renewal.status == 1).count()
    completed = query.filter(Renewal.status == 2).count()
    lost = query.filter(Renewal.status == 3).count()

    total_amount = float(query.with_entities(func.sum(Renewal.renewal_amount)).scalar() or 0)
    completed_amount = float(query.filter(Renewal.status == 2).with_entities(func.sum(Renewal.renewal_amount)).scalar() or 0)

    expire_date = date.today() + timedelta(days=30)
    expiring_soon = query.filter(
        Renewal.renewal_end_date <= expire_date,
        Renewal.renewal_end_date >= date.today(),
        Renewal.status.in_([0, 1])
    ).count()

    renewal_rate = round(completed / total * 100, 1) if total > 0 else 0

    return {
        "code": 200,
        "message": "success",
        "data": {
            "total": total,
            "pending": pending,
            "processing": processing,
            "completed": completed,
            "lost": lost,
            "expiringSoon": expiring_soon,
            "renewalRate": renewal_rate,
            "totalAmount": total_amount,
            "completedAmount": completed_amount
        }
    }


@router.post("/batch-confirm", response_model=dict)
def batch_confirm_renewals(
    ids: List[int] = Body(...),
    confirm_date: Optional[str] = Body(None),
    discount: Optional[float] = Body(None),
    remark: Optional[str] = Body(""),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if not ids:
        raise HTTPException(status_code=400, detail="请选择要确认的续费记录")

    confirmed_count = 0
    failed_ids = []
    for rid in ids:
        renewal = db.query(Renewal).filter(Renewal.id == rid).first()
        if not renewal:
            failed_ids.append(rid)
            continue
        if current_user["role"] == "sales" and renewal.owner_id != current_user["id"]:
            failed_ids.append(rid)
            continue
        if renewal.status != 0:
            failed_ids.append(rid)
            continue

        renewal.status = 1
        if confirm_date:
            renewal.reminder_date = datetime.strptime(confirm_date, "%Y-%m-%d").date() if isinstance(confirm_date, str) else confirm_date
        if discount is not None:
            renewal.renewal_amount = float(renewal.renewal_amount or 0) * (1 - discount / 100)
        if remark:
            renewal.remark = (renewal.remark or "") + f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M')}] 批量确认备注: {remark}"
        confirmed_count += 1

    db.commit()
    return {
        "code": 200,
        "message": f"批量确认完成，成功{confirmed_count}条，失败{len(failed_ids)}条",
        "data": {
            "confirmed_count": confirmed_count,
            "failed_count": len(failed_ids),
            "failed_ids": failed_ids
        }
    }


@router.get("/{renewal_id}", response_model=dict)
def get_renewal_detail(renewal_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    renewal = db.query(Renewal).filter(Renewal.id == renewal_id).first()
    if not renewal:
        raise HTTPException(status_code=404, detail="续费记录不存在")
    _check_renewal_owner(renewal, current_user)
    return {"code": 200, "message": "success", "data": renewal.to_dict()}


@router.post("/", response_model=dict)
def create_renewal(
    contract_id: int = Body(...),
    customer_id: Optional[int] = Body(None),
    renewal_amount: Optional[float] = Body(None),
    renewal_start_date: Optional[str] = Body(None),
    renewal_end_date: str = Body(...),
    status: int = Body(0),
    remark: Optional[str] = Body(""),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="关联合同不存在")

    start_date = None
    if renewal_start_date:
        start_date = datetime.strptime(renewal_start_date, "%Y-%m-%d").date() if isinstance(renewal_start_date, str) else renewal_start_date
    end_date = datetime.strptime(renewal_end_date, "%Y-%m-%d").date() if isinstance(renewal_end_date, str) else renewal_end_date

    new_renewal = Renewal(
        contract_id=contract_id,
        customer_id=customer_id or contract.customer_id,
        renewal_amount=renewal_amount or float(contract.total_amount or 0),
        renewal_start_date=start_date,
        renewal_end_date=end_date,
        status=status,
        owner_id=current_user["id"],
        remark=remark or f"续费申请 - 合同: {contract.contract_name}"
    )
    db.add(new_renewal)
    db.commit()
    db.refresh(new_renewal)
    return {"code": 200, "message": "续费记录创建成功", "data": new_renewal.to_dict()}


@router.put("/{renewal_id}", response_model=dict)
def update_renewal(
    renewal_id: int,
    renewal_end_date: Optional[str] = Body(None),
    renewal_amount: Optional[float] = Body(None),
    status: Optional[int] = Body(None),
    remark: Optional[str] = Body(None),
    reminder_date: Optional[str] = Body(None),
    reminder_status: Optional[int] = Body(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    renewal = db.query(Renewal).filter(Renewal.id == renewal_id).first()
    if not renewal:
        raise HTTPException(status_code=404, detail="续费记录不存在")
    _check_renewal_owner(renewal, current_user)

    if renewal_end_date is not None:
        renewal.renewal_end_date = datetime.strptime(renewal_end_date, "%Y-%m-%d").date() if isinstance(renewal_end_date, str) else renewal_end_date
    if renewal_amount is not None:
        renewal.renewal_amount = renewal_amount
    if status is not None:
        renewal.status = status
    if remark is not None:
        renewal.remark = remark
    if reminder_date is not None:
        renewal.reminder_date = datetime.strptime(reminder_date, "%Y-%m-%d").date() if isinstance(reminder_date, str) else reminder_date
    if reminder_status is not None:
        renewal.reminder_status = reminder_status

    db.commit()
    db.refresh(renewal)
    return {"code": 200, "message": "更新成功", "data": renewal.to_dict()}


@router.delete("/{renewal_id}", response_model=dict)
def delete_renewal(renewal_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    renewal = db.query(Renewal).filter(Renewal.id == renewal_id).first()
    if not renewal:
        raise HTTPException(status_code=404, detail="续费记录不存在")
    _check_renewal_owner(renewal, current_user)
    if renewal.status in [1, 2]:
        raise HTTPException(status_code=400, detail="进行中或已完成的续费记录不能删除")
    db.delete(renewal)
    db.commit()
    return {"code": 200, "message": "删除成功"}


@router.post("/{renewal_id}/to-contract", response_model=dict)
def renew_to_contract(
    renewal_id: int,
    contract_name: Optional[str] = Body(None),
    contract_type: Optional[str] = Body("软件"),
    start_date: Optional[str] = Body(None),
    sign_date: Optional[str] = Body(None),
    remark: Optional[str] = Body(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    from app.services.code_generator import CodeGenerator
    renewal = db.query(Renewal).filter(Renewal.id == renewal_id).first()
    if not renewal:
        raise HTTPException(status_code=404, detail="续费记录不存在")
    _check_renewal_owner(renewal, current_user)

    customer = db.query(Customer).filter(Customer.id == renewal.customer_id).first() if renewal.customer_id else None
    customer_name = customer.company_name if customer else ""

    contract_no = CodeGenerator.generate(db, "contract")
    new_contract = Contract(
        contract_no=contract_no,
        contract_name=contract_name or f"{customer_name} - 续签合同",
        customer_id=renewal.customer_id,
        customer_name=customer_name,
        contract_type=contract_type,
        total_amount=renewal.renewal_amount,
        paid_amount=0,
        start_date=start_date or (renewal.renewal_start_date.isoformat() if renewal.renewal_start_date else None),
        end_date=renewal.renewal_end_date.isoformat() if renewal.renewal_end_date else None,
        sign_date=sign_date,
        remark=remark or f"来源于续费记录(ID:{renewal.id})",
        owner_id=current_user["id"],
        status=0
    )
    db.add(new_contract)
    renewal.status = 2
    db.commit()
    db.refresh(new_contract)
    return {"code": 200, "message": "已转为正式合同", "data": {"contract": new_contract.to_dict(), "renewal": renewal.to_dict()}}
