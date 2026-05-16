from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import SeaCustomer, Customer

router = APIRouter(prefix="/api/sea-customer", tags=["公海客户管理"])


@router.get("/", response_model=dict)
@router.get("/list", response_model=dict)
def get_sea_customer_list(
    page: int = 1,
    size: int = 20,
    keyword: Optional[str] = None,
    industry: Optional[str] = None,
    level: Optional[str] = None,
    year: Optional[int] = None,
    month: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取公海客户列表"""
    query = db.query(SeaCustomer)

    if keyword:
        query = query.filter(
            (SeaCustomer.company_name.contains(keyword)) |
            (SeaCustomer.phone.contains(keyword))
        )
    if industry:
        query = query.filter(SeaCustomer.industry == industry)
    if level:
        query = query.filter(SeaCustomer.level == level)
    
    # 按年份筛选
    if year:
        from sqlalchemy import extract
        query = query.filter(extract('year', SeaCustomer.create_time) == year)
    
    # 按月份筛选
    if month:
        from sqlalchemy import extract
        query = query.filter(extract('month', SeaCustomer.create_time) == month)

    total = query.count()
    items = query.order_by(SeaCustomer.create_time.desc()).offset((page - 1) * size).limit(size).all()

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


@router.post("/{sea_customer_id}/claim", response_model=dict)
def claim_sea_customer(
    sea_customer_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    sea_customer = db.query(SeaCustomer).filter(SeaCustomer.id == sea_customer_id).first()
    if not sea_customer:
        raise HTTPException(status_code=404, detail="公海客户不存在")

    if sea_customer.credit_code:
        existing = db.query(Customer).filter(Customer.credit_code == sea_customer.credit_code).first()
        if existing:
            raise HTTPException(status_code=400, detail=f"客户已存在于我的客户中（{existing.company_name}），不能重复领取")

    customer = Customer(
        company_name=sea_customer.company_name,
        business_status=sea_customer.business_status,
        legal_person=sea_customer.legal_person,
        registered_capital=sea_customer.registered_capital,
        paid_capital=sea_customer.paid_capital,
        establish_date=sea_customer.establish_date,
        approval_date=sea_customer.approval_date,
        business_period=sea_customer.business_period,
        province=sea_customer.province,
        city=sea_customer.city,
        district=sea_customer.district,
        phone=sea_customer.phone,
        additional_phones=sea_customer.additional_phones,
        email=sea_customer.email,
        additional_emails=sea_customer.additional_emails,
        credit_code=sea_customer.credit_code,
        tax_id=sea_customer.tax_id,
        business_reg_no=sea_customer.business_reg_no,
        org_code=sea_customer.org_code,
        insured_count=sea_customer.insured_count,
        company_type=sea_customer.company_type,
        industry=sea_customer.industry,
        former_name=sea_customer.former_name,
        address=sea_customer.address,
        annual_report_address=sea_customer.annual_report_address,
        website=sea_customer.website,
        business_scope=sea_customer.business_scope,
        store_name=sea_customer.store_name,
        is_chain=sea_customer.is_chain,
        contact_person=sea_customer.contact_person,
        level=sea_customer.level,
        source="公海领取",
        tags=sea_customer.tags,
        status=1,
        owner_id=current_user["id"],
        create_by=current_user["id"]
    )
    db.add(customer)
    db.delete(sea_customer)
    db.commit()
    db.refresh(customer)

    return {"code": 200, "message": "领取成功", "data": customer.to_dict()}


@router.get("/stats", response_model=dict)
def get_sea_customer_stats(
    year: Optional[int] = None,
    month: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取公海客户统计数据"""
    from sqlalchemy import func, extract
    
    query = db.query(SeaCustomer)
    
    if year:
        query = query.filter(extract('year', SeaCustomer.create_time) == year)
    if month:
        query = query.filter(extract('month', SeaCustomer.create_time) == month)
    
    total = query.count()
    
    # 按行业统计
    industry_stats = db.query(
        SeaCustomer.industry,
        func.count(SeaCustomer.id).label('count')
    ).group_by(SeaCustomer.industry).all()
    
    # 按等级统计
    level_stats = db.query(
        SeaCustomer.level,
        func.count(SeaCustomer.id).label('count')
    ).group_by(SeaCustomer.level).all()
    
    # 近7天新增
    from datetime import datetime, timedelta
    recent_7_days = datetime.now() - timedelta(days=7)
    recent_count = db.query(SeaCustomer).filter(
        SeaCustomer.create_time >= recent_7_days
    ).count()
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "total": total,
            "recent_7_days": recent_count,
            "by_industry": [{ "name": s[0] or "未分类", "value": s[1] } for s in industry_stats],
            "by_level": [{ "name": s[0] or "未设置", "value": s[1] } for s in level_stats]
        }
    }


@router.post("/batch-claim", response_model=dict)
def batch_claim_sea_customers(
    customer_ids: list[int],
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """批量领取公海客户"""
    claimed_count = 0
    failed_list = []
    
    for sea_id in customer_ids:
        try:
            sea_customer = db.query(SeaCustomer).filter(SeaCustomer.id == sea_id).first()
            if not sea_customer:
                failed_list.append({"id": sea_id, "reason": "不存在"})
                continue
            
            if sea_customer.credit_code:
                existing = db.query(Customer).filter(Customer.credit_code == sea_customer.credit_code).first()
                if existing:
                    failed_list.append({"id": sea_id, "name": sea_customer.company_name, "reason": f"已存在客户({existing.company_name})"})
                    continue
            
            customer = Customer(
                company_name=sea_customer.company_name,
                business_status=sea_customer.business_status,
                legal_person=sea_customer.legal_person,
                registered_capital=sea_customer.registered_capital,
                paid_capital=sea_customer.paid_capital,
                establish_date=sea_customer.establish_date,
                approval_date=sea_customer.approval_date,
                business_period=sea_customer.business_period,
                province=sea_customer.province,
                city=sea_customer.city,
                district=sea_customer.district,
                phone=sea_customer.phone,
                additional_phones=sea_customer.additional_phones,
                email=sea_customer.email,
                additional_emails=sea_customer.additional_emails,
                credit_code=sea_customer.credit_code,
                tax_id=sea_customer.tax_id,
                business_reg_no=sea_customer.business_reg_no,
                org_code=sea_customer.org_code,
                insured_count=sea_customer.insured_count,
                company_type=sea_customer.company_type,
                industry=sea_customer.industry,
                former_name=sea_customer.former_name,
                address=sea_customer.address,
                annual_report_address=sea_customer.annual_report_address,
                website=sea_customer.website,
                business_scope=sea_customer.business_scope,
                store_name=sea_customer.store_name,
                is_chain=sea_customer.is_chain,
                contact_person=sea_customer.contact_person,
                level=sea_customer.level,
                source="公海领取",
                tags=sea_customer.tags,
                status=1,
                owner_id=current_user["id"],
                create_by=current_user["id"]
            )
            db.add(customer)
            db.delete(sea_customer)
            claimed_count += 1
            
        except Exception as e:
            failed_list.append({"id": sea_id, "reason": str(e)[:50]})
            continue
    
    db.commit()
    
    return {
        "code": 200,
        "message": f"批量领取完成，成功{claimed_count}个",
        "data": {
            "success_count": claimed_count,
            "failed_count": len(failed_list),
            "failed_list": failed_list[:10]  # 只返回前10条失败记录
        }
    }
