from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date, datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import Contract, ContractPayment
from app.schemas import ContractCreate, ContractUpdate, ContractPaymentCreate, ContractPaymentUpdate

router = APIRouter(prefix="/api/contract", tags=["合同管理"])


def _check_contract_owner(contract, current_user):
    if current_user["role"] not in ["admin", "sales_manager"] and contract.owner_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="权限不足，只能操作自己的合同")


@router.get("/", response_model=dict)
@router.get("/list", response_model=dict)
def get_contract_list(
    page: int = 1, size: int = 20, keyword: Optional[str] = None,
    status: Optional[int] = None, contract_type: Optional[str] = None,
    customer_id: Optional[int] = None,
    db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)
):
    from sqlalchemy import or_
    query = db.query(Contract)
    if keyword:
        escaped = keyword.replace('%', '\\%').replace('_', '\\_')
        query = query.filter(or_(Contract.contract_no.like(f"%{escaped}%", escape='\\'), Contract.contract_name.like(f"%{escaped}%", escape='\\')))
    if status is not None:
        query = query.filter(Contract.status == status)
    if contract_type:
        query = query.filter(Contract.contract_type == contract_type)
    if customer_id:
        query = query.filter(Contract.customer_id == customer_id)
    if current_user["role"] == "sales":
        query = query.filter(Contract.owner_id == current_user["id"])
    total = query.count()
    items = query.order_by(Contract.create_time.desc()).offset((page - 1) * size).limit(size).all()
    return {"code": 200, "message": "success", "data": {"total": total, "page": page, "size": size, "items": [item.to_dict() for item in items]}}


@router.get("/stats", response_model=dict)
def get_contract_stats(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    from sqlalchemy import func
    query = db.query(Contract)
    if current_user["role"] == "sales":
        query = query.filter(Contract.owner_id == current_user["id"])
    total = query.count()
    draft = query.filter(Contract.status == 0).count()
    executing = query.filter(Contract.status == 1).count()
    completed = query.filter(Contract.status == 2).count()
    total_amount = query.with_entities(func.sum(Contract.total_amount)).scalar() or 0
    paid_amount = query.with_entities(func.sum(Contract.paid_amount)).scalar() or 0
    return {"code": 200, "message": "success", "data": {"total": total, "draft": draft, "executing": executing, "completed": completed, "total_amount": float(total_amount), "paid_amount": float(paid_amount), "unpaid_amount": float(total_amount) - float(paid_amount)}}


@router.get("/stats-dashboard", response_model=dict)
def get_contract_stats_dashboard(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    from sqlalchemy import func
    from datetime import date, timedelta
    query = db.query(Contract)
    if current_user["role"] == "sales":
        query = query.filter(Contract.owner_id == current_user["id"])
    total = query.count()
    total_amount = float(query.with_entities(func.sum(Contract.total_amount)).scalar() or 0)
    paid_amount = float(query.with_entities(func.sum(Contract.paid_amount)).scalar() or 0)
    rate = round(paid_amount / total_amount * 100, 1) if total_amount > 0 else 0

    month_start = date.today().replace(day=1)
    month_new = query.filter(Contract.create_time >= month_start).count()
    month_amount = float(query.filter(Contract.create_time >= month_start).with_entities(func.sum(Contract.total_amount)).scalar() or 0)

    expire_date = date.today() + timedelta(days=30)
    expiring = query.filter(Contract.end_date <= expire_date, Contract.end_date >= date.today(), Contract.status.in_([0, 1])).count()

    avg_days = 0
    completed_contracts = query.filter(Contract.start_date != None, Contract.end_date != None, Contract.status == 2).all()
    if completed_contracts:
        total_days = sum((c.end_date - c.start_date).days for c in completed_contracts if c.start_date and c.end_date)
        avg_days = round(total_days / len(completed_contracts))

    return {"code": 200, "message": "success", "data": {
        "total": total, "totalAmount": total_amount, "paymentRate": rate,
        "monthNewCount": month_new, "monthNewAmount": month_amount,
        "expiringSoon": expiring, "avgCycleDays": avg_days
    }}


@router.post("/create-from-opportunity", response_model=dict)
def create_contract_from_opportunity(
    opportunity_id: int,
    contract_name: Optional[str] = None,
    contract_type: Optional[str] = "软件",
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    sign_date: Optional[str] = None,
    remark: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    from app.models import Opportunity, Customer
    from app.services.code_generator import CodeGenerator
    opportunity = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opportunity:
        raise HTTPException(status_code=404, detail="商机不存在")

    customer = db.query(Customer).filter(Customer.id == opportunity.customer_id).first()
    customer_name = customer.company_name if customer else ""

    contract_no = CodeGenerator.generate(db, "contract")
    new_contract = Contract(
        contract_no=contract_no,
        contract_name=contract_name or f"{customer_name} - 合同",
        customer_id=opportunity.customer_id,
        customer_name=customer_name,
        contract_type=contract_type,
        total_amount=opportunity.amount,
        paid_amount=0,
        start_date=start_date,
        end_date=end_date,
        sign_date=sign_date,
        remark=remark or f"来源于商机: {opportunity.name}",
        owner_id=current_user["id"],
        status=0,
        opportunity_id=opportunity_id
    )
    db.add(new_contract)
    db.commit()
    db.refresh(new_contract)
    return {"code": 200, "message": "合同生成成功", "data": new_contract.to_dict()}


from fastapi import Body

@router.post("/renew", response_model=dict)
def renew_contract_root(
    payload: dict = Body(...),
    db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)
):
    contract_id = payload.get("contract_id")
    new_end_date = payload.get("new_end_date")
    new_amount = payload.get("new_amount")
    remark = payload.get("remark", "")
    if not contract_id or not new_end_date:
        raise HTTPException(status_code=400, detail="缺少必要参数")
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="合同不存在")
    _check_contract_owner(contract, current_user)

    from app.models import Renewal
    new_renewal = Renewal(
        contract_id=contract.id,
        customer_id=contract.customer_id,
        renewal_amount=new_amount or contract.total_amount,
        renewal_start_date=contract.end_date or date.today(),
        renewal_end_date=datetime.strptime(new_end_date, "%Y-%m-%d").date() if isinstance(new_end_date, str) else new_end_date,
        status=0,
        owner_id=current_user["id"],
        remark=remark or f"续签自合同: {contract.contract_name}"
    )
    db.add(new_renewal)
    db.commit()
    db.refresh(new_renewal)
    return {"code": 200, "message": "续签申请已创建", "data": new_renewal.to_dict()}


@router.get("/{contract_id}", response_model=dict)
def get_contract_detail(contract_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="合同不存在")
    _check_contract_owner(contract, current_user)
    result = contract.to_dict()
    payments = db.query(ContractPayment).filter(ContractPayment.contract_id == contract_id).order_by(ContractPayment.payment_date.desc()).all()
    result["payments"] = [p.to_dict() for p in payments]
    return {"code": 200, "message": "success", "data": result}


@router.post("/", response_model=dict)
def create_contract(contract: ContractCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    from app.services.code_generator import CodeGenerator
    if not contract.contract_no:
        contract.contract_no = CodeGenerator.generate(db, "contract")
    new_contract = Contract(**contract.model_dump(), owner_id=current_user["id"])
    db.add(new_contract)
    db.commit()
    db.refresh(new_contract)
    return {"code": 200, "message": "创建成功", "data": new_contract.to_dict()}


@router.put("/{contract_id}", response_model=dict)
def update_contract(contract_id: int, contract: ContractUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not db_contract:
        raise HTTPException(status_code=404, detail="合同不存在")
    _check_contract_owner(db_contract, current_user)
    update_data = contract.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_contract, field, value)
    db.commit()
    db.refresh(db_contract)
    return {"code": 200, "message": "更新成功", "data": db_contract.to_dict()}


@router.put("/{contract_id}/status", response_model=dict)
def update_contract_status(contract_id: int, status_data: dict, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not db_contract:
        raise HTTPException(status_code=404, detail="合同不存在")
    _check_contract_owner(db_contract, current_user)
    new_status = status_data.get("status")
    if new_status not in [0, 1, 2, 3]:
        raise HTTPException(status_code=400, detail="无效的状态值")
    old_status = db_contract.status
    db_contract.status = new_status
    if new_status == 1 and not db_contract.sign_date:
        db_contract.sign_date = date.today()
    db.commit()

    if old_status != 1 and new_status == 1:
        _create_delivery_from_contract(db, db_contract, current_user)

    db.refresh(db_contract)
    return {"code": 200, "message": "状态更新成功", "data": db_contract.to_dict()}


def _create_delivery_from_contract(db, contract, current_user):
    from app.models import Delivery, Customer
    try:
        customer = db.query(Customer).filter(Customer.id == contract.customer_id).first() if contract.customer_id else None
        customer_name = customer.company_name if customer else ""

        from app.services.code_generator import CodeGenerator
        delivery_no = CodeGenerator.generate(db, "delivery")

        new_delivery = Delivery(
            delivery_no=delivery_no,
            customer_id=contract.customer_id,
            customer_name=customer_name,
            contract_id=contract.id,
            delivery_type="软件部署",
            delivery_date=date.today().isoformat() if hasattr(date.today(), 'isoformat') else str(date.today()),
            status=0,
            remark=f"来源于合同: {contract.contract_name}",
            owner_id=current_user["id"]
        )
        db.add(new_delivery)
        db.commit()
        from app.utils.logger import get_logger
        logger = get_logger(__name__)
        logger.info(f"自动创建交付任务: {delivery_no} from contract {contract.contract_no}")
    except Exception as e:
        from app.utils.logger import get_logger
        logger = get_logger(__name__)
        logger.error(f"自动创建交付任务失败: {str(e)}")


@router.delete("/{contract_id}", response_model=dict)
def delete_contract(contract_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not db_contract:
        raise HTTPException(status_code=404, detail="合同不存在")
    _check_contract_owner(db_contract, current_user)
    if db_contract.status == 1:
        raise HTTPException(status_code=400, detail="执行中的合同不能删除")
    db.query(ContractPayment).filter(ContractPayment.contract_id == contract_id).delete()
    db.delete(db_contract)
    db.commit()
    return {"code": 200, "message": "删除成功"}


@router.get("/{contract_id}/payments", response_model=dict)
def get_contract_payments(contract_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    payments = db.query(ContractPayment).filter(ContractPayment.contract_id == contract_id).order_by(ContractPayment.payment_date.desc()).all()
    return {"code": 200, "message": "success", "data": [p.to_dict() for p in payments]}


@router.post("/{contract_id}/payment", response_model=dict)
def create_contract_payment(contract_id: int, payment: ContractPaymentCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="合同不存在")
    _check_contract_owner(contract, current_user)

    new_paid = (contract.paid_amount or 0) + payment.amount
    if contract.total_amount and new_paid > contract.total_amount:
        raise HTTPException(status_code=400, detail="回款金额超出合同总额，请检查金额后重试")

    new_payment = ContractPayment(
        contract_id=contract_id, customer_id=payment.customer_id or contract.customer_id,
        amount=payment.amount, payment_date=payment.payment_date,
        payment_method=payment.payment_method, payment_no=payment.payment_no,
        remark=payment.remark, owner_id=current_user["id"]
    )
    db.add(new_payment)
    contract.paid_amount = new_paid
    if contract.paid_amount >= contract.total_amount and contract.status == 1:
        contract.status = 2
    db.commit()
    db.refresh(new_payment)
    return {"code": 200, "message": "回款记录创建成功", "data": new_payment.to_dict()}


@router.put("/payment/{payment_id}", response_model=dict)
def update_contract_payment(payment_id: int, payment: ContractPaymentUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_payment = db.query(ContractPayment).filter(ContractPayment.id == payment_id).first()
    if not db_payment:
        raise HTTPException(status_code=404, detail="回款记录不存在")
    old_amount = db_payment.amount
    update_data = payment.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_payment, field, value)
    if payment.amount is not None and payment.amount != old_amount:
        contract = db.query(Contract).filter(Contract.id == db_payment.contract_id).first()
        if contract:
            new_paid = (contract.paid_amount or 0) - old_amount + payment.amount
            if contract.total_amount and new_paid > contract.total_amount:
                raise HTTPException(status_code=400, detail="回款金额超出合同总额")
            contract.paid_amount = new_paid
    db.commit()
    db.refresh(db_payment)
    return {"code": 200, "message": "回款记录更新成功", "data": db_payment.to_dict()}


@router.delete("/payment/{payment_id}", response_model=dict)
def delete_contract_payment(payment_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_payment = db.query(ContractPayment).filter(ContractPayment.id == payment_id).first()
    if not db_payment:
        raise HTTPException(status_code=404, detail="回款记录不存在")
    contract = db.query(Contract).filter(Contract.id == db_payment.contract_id).first()
    if contract:
        contract.paid_amount = max(0, (contract.paid_amount or 0) - db_payment.amount)
    db.delete(db_payment)
    db.commit()
    return {"code": 200, "message": "回款记录删除成功"}


@router.post("/{contract_id}/renew", response_model=dict)
def renew_contract(
    contract_id: int,
    new_end_date: str = Body(...),
    new_amount: Optional[float] = Body(None),
    remark: str = Body(""),
    db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)
):
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="合同不存在")
    _check_contract_owner(contract, current_user)

    from app.models import Renewal
    new_renewal = Renewal(
        contract_id=contract.id,
        customer_id=contract.customer_id,
        renewal_amount=new_amount or contract.total_amount,
        renewal_start_date=contract.end_date or date.today(),
        renewal_end_date=datetime.strptime(new_end_date, "%Y-%m-%d").date() if isinstance(new_end_date, str) else new_end_date,
        status=0,
        owner_id=current_user["id"],
        remark=remark or f"续签自合同: {contract.contract_name}"
    )
    db.add(new_renewal)
    db.commit()
    db.refresh(new_renewal)
    return {"code": 200, "message": "续签申请已创建", "data": new_renewal.to_dict()}


import os
from fastapi import UploadFile, File

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'uploads', 'contract_attachments')
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/{contract_id}/attachment", response_model=dict)
async def upload_contract_attachment(contract_id: int, file: UploadFile = File(...), db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="合同不存在")
    file_ext = os.path.splitext(file.filename)[1]
    filename = f"contract_{contract_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}{file_ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    content = await file.read()
    with open(filepath, 'wb') as f:
        f.write(content)
    return {"code": 200, "message": "上传成功", "data": {"filename": filename, "original_name": file.filename, "size": len(content)}}


@router.get("/{contract_id}/attachments", response_model=dict)
def list_contract_attachments(contract_id: int):
    files = []
    if os.path.exists(UPLOAD_DIR):
        for f in os.listdir(UPLOAD_DIR):
            if f.startswith(f"contract_{contract_id}_"):
                filepath = os.path.join(UPLOAD_DIR, f)
                stat = os.stat(filepath)
                files.append({"filename": f, "size": stat.st_size, "upload_time": datetime.fromtimestamp(stat.st_ctime).isoformat()})
    return {"code": 200, "message": "success", "data": files}


@router.delete("/{contract_id}/attachment/{filename}", response_model=dict)
def delete_contract_attachment(contract_id: int, filename: str):
    filepath = os.path.join(UPLOAD_DIR, filename)
    if os.path.exists(filepath) and filename.startswith(f"contract_{contract_id}_"):
        os.remove(filepath)
        return {"code": 200, "message": "删除成功"}
    raise HTTPException(status_code=404, detail="文件不存在")


@router.get("/{contract_id}/attachment/{filename}/download")
def download_contract_attachment(contract_id: int, filename: str):
    from fastapi.responses import FileResponse
    filepath = os.path.join(UPLOAD_DIR, filename)
    if os.path.exists(filepath) and filename.startswith(f"contract_{contract_id}_"):
        return FileResponse(filepath, filename=filename)
    raise HTTPException(status_code=404, detail="文件不存在")
