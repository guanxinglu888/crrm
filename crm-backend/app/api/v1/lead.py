import logging
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional, List
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import Lead, Customer
from app.schemas import LeadCreate, LeadUpdate

router = APIRouter(prefix="/api/lead", tags=["线索管理"])

logger = logging.getLogger(__name__)


def _check_lead_owner(lead, current_user):
    if current_user["role"] not in ["admin", "sales_manager"] and lead.owner_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="权限不足，只能操作自己的线索")


def _escape_like(keyword):
    return keyword.replace('%', '\\%').replace('_', '\\_')


def _check_duplicate_leads(db, phone, email, company_name):
    conditions = []
    if phone:
        conditions.append(Lead.phone == phone)
    if email:
        conditions.append(Lead.email == email)
    if company_name:
        conditions.append(Lead.company_name == company_name)
    if not conditions:
        return None
    dup_leads = db.query(Lead).filter(
        or_(*conditions),
        Lead.status != 2
    ).limit(5).all()
    if dup_leads:
        logger.info("发现重复线索: phone=%s, email=%s, company=%s, 数量=%d",
                     phone, email, company_name, len(dup_leads))
        dup_data = []
        for dup in dup_leads:
            dup_data.append({
                "id": dup.id,
                "company_name": dup.company_name,
                "contact_person": dup.contact_person,
                "phone": dup.phone,
                "email": dup.email,
                "source": dup.source,
                "status": dup.status,
                "create_time": dup.create_time.isoformat() if dup.create_time else None
            })
        return {
            "code": 409,
            "message": f"发现{len(dup_data)}条重复线索",
            "data": {
                "is_duplicate": True,
                "duplicates": dup_data,
                "duplicate_count": len(dup_data)
            }
        }
    return None


@router.get("/list", response_model=dict)
def get_lead_list(
    page: int = 1, size: int = 20, keyword: Optional[str] = None,
    source: Optional[str] = None, level: Optional[str] = None, status: Optional[int] = None,
    db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)
):
    from sqlalchemy import or_
    query = db.query(Lead)
    if keyword:
        escaped = _escape_like(keyword)
        query = query.filter(or_(Lead.company_name.like(f"%{escaped}%", escape='\\'), Lead.contact_person.like(f"%{escaped}%", escape='\\'), Lead.phone.like(f"%{escaped}%", escape='\\')))
    if source:
        query = query.filter(Lead.source == source)
    if level:
        query = query.filter(Lead.level == level)
    if status is not None:
        query = query.filter(Lead.status == status)
    if current_user["role"] == "sales":
        query = query.filter(Lead.owner_id == current_user["id"])
    total = query.count()
    items = query.order_by(Lead.create_time.desc()).offset((page - 1) * size).limit(size).all()
    return {"code": 200, "message": "success", "data": {"total": total, "page": page, "size": size, "items": [item.to_dict() for item in items]}}


@router.get("/stats", response_model=dict)
def get_lead_stats(
    db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)
):
    from sqlalchemy import func
    query = db.query(Lead)
    if current_user["role"] == "sales":
        query = query.filter(Lead.owner_id == current_user["id"])
    total = query.count()
    
    # Single pass aggregation using SQL GROUP BY for better performance
    source_results = query.with_entities(Lead.source, func.count(Lead.id)).group_by(Lead.source).all()
    by_source = {source or "未知": count for source, count in source_results}
    
    level_results = query.with_entities(Lead.level, func.count(Lead.id)).group_by(Lead.level).all()
    by_level = {level or "未知": count for level, count in level_results}
    
    status_results = query.with_entities(Lead.status, func.count(Lead.id)).group_by(Lead.status).all()
    by_status = {status: count for status, count in status_results}
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "total": total,
            "by_source": by_source,
            "by_level": by_level,
            "by_status": by_status
        }
    }


@router.post("/", response_model=dict)
def create_lead(lead: LeadCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    dup_check = _check_duplicate_leads(db, lead.phone, lead.email, lead.company_name)
    if dup_check:
        return dup_check
    new_lead = Lead(**lead.model_dump(), owner_id=current_user["id"])
    db.add(new_lead)
    db.commit()
    db.refresh(new_lead)
    return {"code": 200, "message": "线索创建成功", "data": new_lead.to_dict()}


@router.post("/check-duplicate", response_model=dict)
def check_lead_duplicate(
    phone: Optional[str] = None,
    email: Optional[str] = None,
    company_name: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    duplicates = _check_duplicate_leads(db, phone, email, company_name)
    if duplicates:
        return {"code": 200, "message": "发现重复线索", "data": {"is_duplicate": True, "duplicates": duplicates}}
    return {"code": 200, "message": "未发现重复", "data": {"is_duplicate": False, "duplicates": []}}


@router.put("/{lead_id}", response_model=dict)
def update_lead(lead_id: int, lead: LeadUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not db_lead:
        raise HTTPException(status_code=404, detail="线索不存在")
    _check_lead_owner(db_lead, current_user)
    update_data = lead.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_lead, field, value)
    db.commit()
    db.refresh(db_lead)
    return {"code": 200, "message": "线索信息更新成功", "data": db_lead.to_dict()}


@router.delete("/{lead_id}", response_model=dict)
def delete_lead(lead_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not db_lead:
        raise HTTPException(status_code=404, detail="线索不存在")
    _check_lead_owner(db_lead, current_user)
    db.delete(db_lead)
    db.commit()
    return {"code": 200, "message": "线索删除成功"}


@router.post("/{lead_id}/convert", response_model=dict)
def convert_lead_to_customer(lead_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not db_lead:
        raise HTTPException(status_code=404, detail="线索不存在")
    _check_lead_owner(db_lead, current_user)
    if db_lead.status == 2:
        raise HTTPException(status_code=400, detail="该线索已转化，不能重复转化")

    budget_range = None
    if db_lead.budget_range_min is not None and db_lead.budget_range_max is not None:
        budget_range = f"{db_lead.budget_range_min}-{db_lead.budget_range_max}"
    elif db_lead.budget_range_min is not None:
        budget_range = f"{db_lead.budget_range_min}以上"

    lead_score = db_lead.lead_score if hasattr(db_lead, 'lead_score') else 0
    quality_grade = db_lead.quality_grade if hasattr(db_lead, 'quality_grade') else db_lead.level
    customer = Customer(
        company_name=db_lead.company_name,
        contact_person=db_lead.contact_person,
        phone=db_lead.phone,
        email=db_lead.email,
        province=db_lead.province,
        city=db_lead.city,
        address=db_lead.address,
        industry=db_lead.industry,
        source=db_lead.source,
        level=quality_grade or db_lead.level,
        owner_id=current_user["id"],
        status=1,
        create_by=current_user["id"],
        budget_range=budget_range,
        customer_score=lead_score,
        is_decision_maker=db_lead.is_decision_maker if hasattr(db_lead, 'is_decision_maker') else False,
        decision_role=db_lead.decision_role if hasattr(db_lead, 'decision_role') else None,
        contact_wechat=db_lead.contact_wechat if hasattr(db_lead, 'contact_wechat') else None,
        contact_qq=db_lead.contact_qq if hasattr(db_lead, 'contact_qq') else None,
        employee_count=db_lead.employee_count if hasattr(db_lead, 'employee_count') else None,
        annual_revenue=db_lead.annual_revenue if hasattr(db_lead, 'annual_revenue') else None,
        converted_from_lead_id=db_lead.id,
        website=db_lead.website if hasattr(db_lead, 'website') else None,
        tags=db_lead.tags if hasattr(db_lead, 'tags') else None
    )
    db.add(customer)
    db.flush()

    db_lead.status = 2
    db_lead.convert_time = datetime.now()
    db_lead.customer_id = customer.id

    db.commit()
    db.refresh(customer)

    logger.info("线索转化成功: lead_id=%d, customer_id=%d, company=%s", db_lead.id, customer.id, customer.company_name)

    return {"code": 200, "message": "线索转化客户成功", "data": {"lead": db_lead.to_dict(), "customer": customer.to_dict()}}


# 统计卡片数据 - 前端LeadList.vue顶部4个统计卡片
@router.get("/stats-dashboard", response_model=dict)
def get_lead_stats_dashboard(
    db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)
):
    from sqlalchemy import func
    query = db.query(Lead)
    if current_user["role"] == "sales":
        query = query.filter(Lead.owner_id == current_user["id"])

    # Use single query with conditional aggregation for better performance
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    
    result = query.with_entities(
        func.count(Lead.id).label('total'),
        func.sum(func.if_(Lead.create_time >= today_start, 1, 0)).label('today_new'),
        func.sum(func.if_(Lead.status.in_([1, 2]), 1, 0)).label('contacted'),
        func.sum(func.if_(Lead.status == 0, 1, 0)).label('pending')
    ).first()
    
    total = result.total if result else 0
    today_new = result.today_new if result else 0
    contacted = result.contacted if result else 0
    pending_follow_up = result.pending if result else 0

    return {
        "code": 200,
        "message": "success",
        "data": {
            "total": total,
            "todayNew": today_new,
            "contacted": contacted,
            "pendingFollowUp": pending_follow_up
        }
    }


# 来源分布标签
@router.get("/source-stats", response_model=dict)
def get_lead_source_stats(
    db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)
):
    from sqlalchemy import func
    query = db.query(Lead.source, func.count(Lead.id).label('cnt'))
    if current_user["role"] == "sales":
        query = query.filter(Lead.owner_id == current_user["id"])
    results = query.group_by(Lead.source).all()
    source_list = [{"source": r[0] or "未知", "count": r[1]} for r in results]
    return {"code": 200, "message": "success", "data": source_list}


# 批量转化线索为客户
@router.post("/batch-convert", response_model=dict)
def batch_convert_leads(
    ids: List[int] = Body(...),
    db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)
):
    converted = []
    failed = []
    for lead_id in ids:
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        if not lead:
            failed.append({"id": lead_id, "reason": "线索不存在"})
            continue
        # Check ownership before conversion
        if current_user["role"] not in ["admin", "sales_manager"] and lead.owner_id != current_user["id"]:
            failed.append({"id": lead_id, "reason": "无权操作该线索"})
            continue
        if lead.status == 2:
            failed.append({"id": lead_id, "reason": "已转化"})
            continue
        customer = Customer(
            company_name=lead.company_name,
            contact_person=lead.contact_person,
            phone=lead.phone,
            email=lead.email,
            province=lead.province,
            city=lead.city,
            address=lead.address,
            industry=lead.industry,
            source=lead.source,
            level=lead.level,
            owner_id=current_user["id"],
            status=1,
            create_by=current_user["id"]
        )
        db.add(customer)
        db.flush()
        lead.status = 2
        lead.convert_time = datetime.now()
        lead.customer_id = customer.id
        converted.append({"id": lead_id, "customer_id": customer.id})
    db.commit()
    return {"code": 200, "message": f"批量转化完成，成功{len(converted)}条，失败{len(failed)}条", "data": {"converted": converted, "failed": failed}}


# 批量分配线索
@router.post("/batch-assign", response_model=dict)
def batch_assign_leads(
    ids: List[int] = Body(...),
    owner_id: int = Body(...),
    remark: str = Body(""),
    db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="只有管理员和销售经理可以分配线索")
    count = 0
    failed = []
    for lead_id in ids:
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        if not lead:
            failed.append({"id": lead_id, "reason": "线索不存在"})
            continue
        # Check if current user has permission to assign this lead
        if current_user["role"] == "sales_manager" and lead.owner_id is not None and lead.owner_id != current_user["id"]:
            # Sales manager can only assign leads they own or unassigned leads
            failed.append({"id": lead_id, "reason": "无权分配该线索"})
            continue
        lead.owner_id = owner_id
        lead.status = 1
        if remark:
            old_remark = lead.remark or ""
            lead.remark = old_remark + f"\n[批量分配 {datetime.now().strftime('%Y-%m-%d %H:%M')}] 分配给用户{owner_id}，备注:{remark}"
        count += 1
    db.commit()
    return {"code": 200, "message": f"成功分配{count}条线索" + (f"，失败{len(failed)}条" if failed else ""), "data": {"assigned": count, "failed": failed}}
