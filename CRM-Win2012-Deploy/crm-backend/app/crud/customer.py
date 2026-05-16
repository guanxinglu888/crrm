from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional
from app.models import Customer
from app.schemas import CustomerCreate, CustomerUpdate


def get_customer(db: Session, customer_id: int) -> Optional[Customer]:
    """获取单个客户"""
    return db.query(Customer).filter(Customer.id == customer_id).first()


def get_customers(
    db: Session,
    page: int = 1,
    size: int = 20,
    keyword: Optional[str] = None,
    industry: Optional[str] = None,
    province: Optional[str] = None,
    city: Optional[str] = None,
    level: Optional[str] = None,
    source: Optional[str] = None,
    status: Optional[int] = None,
    owner_id: Optional[int] = None
) -> tuple[List[Customer], int]:
    """获取客户列表(分页+筛选)"""
    query = db.query(Customer)

    # 关键词搜索
    if keyword:
        query = query.filter(
            or_(
                Customer.company_name.like(f"%{keyword}%"),
                Customer.phone.like(f"%{keyword}%"),
                Customer.credit_code.like(f"%{keyword}%"),
                Customer.contact_person.like(f"%{keyword}%")
            )
        )

    # 筛选条件
    if industry:
        query = query.filter(Customer.industry == industry)
    if province:
        query = query.filter(Customer.province == province)
    if city:
        query = query.filter(Customer.city == city)
    if level:
        query = query.filter(Customer.level == level)
    if source:
        query = query.filter(Customer.source == source)
    if status is not None:
        query = query.filter(Customer.status == status)
    if owner_id is not None:
        query = query.filter(Customer.owner_id == owner_id)

    # 总数
    total = query.count()

    # 分页
    items = query.order_by(Customer.create_time.desc()).offset((page - 1) * size).limit(size).all()

    return items, total


def create_customer(db: Session, customer: CustomerCreate, create_by: int) -> Customer:
    """创建客户"""
    db_customer = Customer(**customer.model_dump(), create_by=create_by)
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    return db_customer


def update_customer(db: Session, customer_id: int, customer: CustomerUpdate) -> Optional[Customer]:
    """更新客户"""
    db_customer = get_customer(db, customer_id)
    if not db_customer:
        return None

    update_data = customer.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_customer, field, value)

    db.commit()
    db.refresh(db_customer)
    return db_customer


def delete_customer(db: Session, customer_id: int) -> bool:
    """删除客户(软删除)"""
    db_customer = get_customer(db, customer_id)
    if not db_customer:
        return False
    db.delete(db_customer)
    db.commit()
    return True


def release_to_sea(db: Session, customer_id: int, current_user_id: int = None):
    """释放客户到公海 - 将客户数据转移到公海客户表"""
    from app.models import SeaCustomer
    db_customer = get_customer(db, customer_id)
    if not db_customer:
        return None

    customer_data = {
        'company_name': db_customer.company_name,
        'business_status': db_customer.business_status,
        'legal_person': db_customer.legal_person,
        'registered_capital': db_customer.registered_capital,
        'paid_capital': db_customer.paid_capital,
        'establish_date': db_customer.establish_date,
        'approval_date': db_customer.approval_date,
        'business_period': db_customer.business_period,
        'province': db_customer.province,
        'city': db_customer.city,
        'district': db_customer.district,
        'phone': db_customer.phone,
        'additional_phones': db_customer.additional_phones,
        'email': db_customer.email,
        'additional_emails': db_customer.additional_emails,
        'credit_code': db_customer.credit_code,
        'tax_id': db_customer.tax_id,
        'business_reg_no': db_customer.business_reg_no,
        'org_code': db_customer.org_code,
        'insured_count': db_customer.insured_count,
        'company_type': db_customer.company_type,
        'industry': db_customer.industry,
        'former_name': db_customer.former_name,
        'address': db_customer.address,
        'annual_report_address': db_customer.annual_report_address,
        'website': db_customer.website,
        'business_scope': db_customer.business_scope,
        'store_name': db_customer.store_name,
        'is_chain': db_customer.is_chain,
        'enter_reason': '销售释放',
        'claim_count': 0,
        'last_owner_id': current_user_id or db_customer.owner_id,
    }

    sea_customer = SeaCustomer(**customer_data)
    db.add(sea_customer)
    db.delete(db_customer)
    db.flush()
    db.commit()
    db.refresh(sea_customer)
    return sea_customer


def import_customers(db: Session, customers: list[dict], create_by: int) -> dict:
    """批量导入客户(支持爱企查模板)"""
    success_count = 0
    fail_count = 0
    errors = []

    for idx, data in enumerate(customers):
        try:
            # 检查统一社会信用代码是否已存在
            if data.get("credit_code"):
                existing = db.query(Customer).filter(
                    Customer.credit_code == data["credit_code"]
                ).first()
                if existing:
                    fail_count += 1
                    errors.append({"row": idx + 1, "error": "统一社会信用代码已存在"})
                    continue

            # 检查企业名称是否已存在
            if data.get("company_name"):
                existing = db.query(Customer).filter(
                    Customer.company_name == data["company_name"]
                ).first()
                if existing:
                    fail_count += 1
                    errors.append({"row": idx + 1, "error": "企业名称已存在"})
                    continue

            # 创建客户
            customer = Customer(**data, create_by=create_by, status=1)
            db.add(customer)
            success_count += 1
        except Exception as e:
            fail_count += 1
            errors.append({"row": idx + 1, "error": str(e)})

    db.commit()
    return {
        "success_count": success_count,
        "fail_count": fail_count,
        "errors": errors
    }
