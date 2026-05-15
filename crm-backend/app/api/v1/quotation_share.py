"""
报价单微信分享链接模块 - 生成加密H5链接供微信转发
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from datetime import datetime, timedelta
import jwt
import secrets
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

SECRET_KEY = "crm-quotation-share-secret-key-2026"

@router.post("/{quotation_id}/share", response_model=dict)
def generate_share_link(
    quotation_id: int,
    days: int = 7,
    enable_password: bool = True,
    allow_download: bool = False,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    from app.models import QuotationEnhanced
    quotation = db.query(QuotationEnhanced).filter(QuotationEnhanced.id == quotation_id).first()
    if not quotation:
        raise HTTPException(status_code=404, detail="报价单不存在")
    
    password = f"{secrets.randbelow(900000) + 100000}" if enable_password else None
    expire_at = datetime.now() + timedelta(days=days)
    
    payload = {
        "quotation_id": quotation_id,
        "creator_id": current_user["id"],
        "expire_at": expire_at.timestamp(),
        "enable_password": enable_password,
        "allow_download": allow_download,
        "password": password,
        "created_at": datetime.now().timestamp()
    }
    
    share_token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
    
    db_share = QuotationShareLog(
        quotation_id=quotation_id,
        share_token=share_token,
        access_password=password,
        expire_at=expire_at,
        created_by=current_user["id"],
        view_count=0
    )
    db.add(db_share)
    db.commit()
    db.refresh(db_share)
    
    share_url = f"https://crm.example.com/share/quotation/{share_token}"
    logger.info("生成报价单分享链接: quotation_id=%d, share_id=%d, 有效期=%d天",
                quotation_id, db_share.id, days)
    
    return {
        "code": 200,
        "message": "生成成功",
        "data": {
            "share_id": db_share.id,
            "share_url": share_url,
            "access_password": password,
            "expire_at": expire_at.strftime("%Y-%m-%d %H:%M:%S"),
            "days_valid": days,
            "allow_download": allow_download
        }
    }

@router.get("/quotation/{token}", response_model=dict)
def view_shared_quotation(token: str, db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="链接已过期")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="链接无效")
    
    if datetime.now().timestamp() > payload["expire_at"]:
        raise HTTPException(status_code=401, detail="链接已过期")
    
    from app.models import QuotationEnhanced
    quotation = db.query(QuotationEnhanced).filter(QuotationEnhanced.id == payload["quotation_id"]).first()
    if not quotation:
        raise HTTPException(status_code=404, detail="报价单不存在")
    
    return {
        "code": 200,
        "message": "获取成功",
        "data": {
            "quotation_id": quotation.id,
            "quotation_code": quotation.quotation_code,
            "customer_name": quotation.customer_name,
            "total_amount": quotation.total_amount,
            "valid_until": quotation.valid_until,
            "enable_password": payload["enable_password"],
            "allow_download": payload["allow_download"],
            "creator_name": quotation.created_by
        }
    }

@router.post("/share/verify-password", response_model=dict)
def verify_share_password(token: str, password: str, db: Session = Depends(get_db)):
    from app.models import QuotationShareLog
    share_log = db.query(QuotationShareLog).filter(
        QuotationShareLog.share_token == token,
        QuotationShareLog.access_password == password
    ).first()
    
    if not share_log:
        return {"code": 400, "message": "密码错误"}
    
    share_log.view_count = (share_log.view_count or 0) + 1
    share_log.last_view_at = datetime.now()
    db.commit()
    
    logger.info("验证分享密码成功: share_id=%d, 查看次数=%d", share_log.id, share_log.view_count)
    
    return {"code": 200, "message": "验证成功"}

@router.post("/share/record-view", response_model=dict)
def record_view(share_id: int, view_ip: str = "", view_device: str = "", db: Session = Depends(get_db)):
    from app.models import QuotationShareView, QuotationShareLog
    
    share_log = db.query(QuotationShareLog).filter(QuotationShareLog.id == share_id).first()
    if not share_log:
        raise HTTPException(status_code=404, detail="分享记录不存在")
    
    view_record = QuotationShareView(
        share_id=share_id,
        view_time=datetime.now(),
        view_ip=view_ip,
        view_device=view_device,
        duration_seconds=0
    )
    db.add(view_record)
    
    share_log.view_count = (share_log.view_count or 0) + 1
    share_log.last_view_at = datetime.now()
    db.commit()
    
    return {"code": 200, "message": "记录成功"}
