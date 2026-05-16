from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/message", tags=["消息发送"])


class SmsRequest(BaseModel):
    phone: str
    content: str
    template_id: Optional[str] = None


class EmailRequest(BaseModel):
    email: str
    subject: str
    content: str
    cc_email: Optional[str] = None


@router.post("/send-sms", response_model=dict)
def send_sms(
    request: SmsRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="无权限")

    logger.info(f"用户 {current_user.get('username')} 发送短信到 {request.phone}: {request.content[:50]}...")

    return {
        "code": 200,
        "message": "短信发送成功（模拟）",
        "data": {
            "phone": request.phone,
            "content": request.content,
            "send_time": str(datetime.now())
        }
    }


@router.post("/send-email", response_model=dict)
def send_email(
    request: EmailRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="无权限")

    logger.info(f"用户 {current_user.get('username')} 发送邮件到 {request.email}: {request.subject}")

    return {
        "code": 200,
        "message": "邮件发送成功（模拟）",
        "data": {
            "to": request.email,
            "cc": request.cc_email,
            "subject": request.subject,
            "send_time": str(datetime.now())
        }
    }


@router.post("/send-quotation-email", response_model=dict)
def send_quotation_email(
    quotation_id: int,
    to_email: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    from app.models import Quotation, Customer
    quotation = db.query(Quotation).filter(Quotation.id == quotation_id).first()
    if not quotation:
        raise HTTPException(status_code=404, detail="报价单不存在")

    customer = db.query(Customer).filter(Customer.id == quotation.customer_id).first()

    subject = f"报价单 {quotation.quotation_no}"
    content = f"""
    尊敬的 {customer.company_name if customer else '客户'}：

    感谢您的关注！附件是您所需的报价单，请查收。

    如有任何问题，请随时与我们联系。

    此致
    敬礼
    """

    logger.info(f"用户 {current_user.get('username')} 发送报价单邮件: {quotation_id}")

    return {
        "code": 200,
        "message": "报价单邮件发送成功（模拟）",
        "data": {
            "quotation_id": quotation_id,
            "to": to_email,
            "subject": subject
        }
    }


@router.post("/send-contract-email", response_model=dict)
def send_contract_email(
    contract_id: int,
    to_email: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    from app.models import Contract, Customer
    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="合同不存在")

    customer = db.query(Customer).filter(Customer.id == contract.customer_id).first()

    subject = f"合同 {contract.contract_no}"
    content = f"""
    尊敬的 {customer.company_name if customer else '客户'}：

    感谢您的信任！附件是您的合同，请查收。

    如有任何问题，请随时与我们联系。

    此致
    敬礼
    """

    logger.info(f"用户 {current_user.get('username')} 发送合同邮件: {contract_id}")

    return {
        "code": 200,
        "message": "合同邮件发送成功（模拟）",
        "data": {
            "contract_id": contract_id,
            "to": to_email,
            "subject": subject
        }
    }


@router.post("/batch-sms", response_model=dict)
def batch_send_sms(
    phones: list,
    content: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="无权限")

    sent = len(phones)
    logger.info(f"用户 {current_user.get('username')} 批量发送短信到 {sent} 个号码")

    return {
        "code": 200,
        "message": f"批量短信发送成功，共发送 {sent} 条",
        "data": {"total": sent, "phones": phones}
    }
