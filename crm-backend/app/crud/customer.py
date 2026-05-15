from sqlalchemy.orm import Session
from sqlalchemy import text, or_
from typing import List, Optional
from app.models import Customer, SeaCustomer
from app.schemas import CustomerCreate, CustomerUpdate


def get_customer(db: Session, customer_id: int) -> Optional[dict]:
    """获取单个客户"""
    row = db.execute(text("SELECT * FROM customer WHERE id = :id LIMIT 1"), {"id": customer_id}).fetchone()
    if not row:
        return None
    return dict(row._mapping)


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
) -> tuple[List[dict], int]:
    """获取客户列表(分页+筛选) - 使用原生SQL避免AmbiguousColumnError"""
    where_conditions = []
    params: dict = {}

    if keyword:
        where_conditions.append(
            "(company_name LIKE :kw OR phone LIKE :kw OR credit_code LIKE :kw OR contact_person LIKE :kw)"
        )
        params["kw"] = f"%{keyword}%"

    if industry:
        where_conditions.append("industry = :industry")
        params["industry"] = industry
    if province:
        where_conditions.append("province = :province")
        params["province"] = province
    if city:
        where_conditions.append("city = :city")
        params["city"] = city
    if level:
        where_conditions.append("`level` = :level")
        params["level"] = level
    if source:
        where_conditions.append("source = :source")
        params["source"] = source
    if status is not None:
        where_conditions.append("status = :status")
        params["status"] = status
    if owner_id is not None:
        where_conditions.append("owner_id = :owner_id")
        params["owner_id"] = owner_id

    where_sql = " AND ".join(where_conditions) if where_conditions else "1=1"

    count_sql = text(f"SELECT COUNT(*) FROM customer WHERE {where_sql}")
    total = db.execute(count_sql, params).scalar()

    offset = (page - 1) * size
    data_sql = text(f"SELECT * FROM customer WHERE {where_sql} ORDER BY create_time DESC LIMIT :limit OFFSET :offset")
    params["limit"] = size
    params["offset"] = offset

    rows = db.execute(data_sql, params).fetchall()
    items = [dict(row._mapping) for row in rows]

    return items, total


def create_customer(db: Session, customer: CustomerCreate, create_by: int) -> dict:
    """创建客户"""
    data = customer.model_dump()
    data["create_by"] = create_by
    data["status"] = data.get("status", 1)

    cols = ", ".join(f"`{k}`" for k in data.keys())
    placeholders = ", ".join(f":{k}" for k in data.keys())
    sql = text(f"INSERT INTO customer ({cols}) VALUES ({placeholders})")
    result = db.execute(sql, data)
    db.commit()

    customer_id = result.lastrowid
    return get_customer(db, customer_id)


def update_customer(db: Session, customer_id: int, customer: CustomerUpdate) -> Optional[dict]:
    """更新客户"""
    existing = get_customer(db, customer_id)
    if not existing:
        return None

    update_data = customer.model_dump(exclude_unset=True)
    if not update_data:
        return existing

    set_clause = ", ".join(f"`{k}` = :{k}" for k in update_data.keys())
    update_data["id"] = customer_id
    sql = text(f"UPDATE customer SET {set_clause} WHERE id = :id")
    db.execute(sql, update_data)
    db.commit()

    return get_customer(db, customer_id)


def delete_customer(db: Session, customer_id: int) -> bool:
    """删除客户"""
    existing = get_customer(db, customer_id)
    if not existing:
        return False

    db.execute(text("DELETE FROM customer WHERE id = :id"), {"id": customer_id})
    db.commit()
    return True


def release_to_sea(db: Session, customer_id: int, current_user_id: int = None):
    """释放客户到公海"""
    db_customer = get_customer(db, customer_id)
    if not db_customer:
        return None

    sea_fields = [
        'company_name', 'entid', 'business_status', 'legal_person', 'registered_capital',
        'paid_capital', 'establish_date', 'approval_date', 'business_period',
        'province', 'city', 'district', 'phone', 'additional_phones',
        'email', 'additional_emails', 'credit_code', 'tax_id', 'business_reg_no',
        'org_code', 'insured_count', 'company_type', 'industry', 'former_name',
        'address', 'annual_report_address', 'website', 'business_scope',
        'store_name', 'is_chain', 'contact_person', 'level', 'source', 'tags'
    ]

    customer_data = {f: db_customer.get(f) for f in sea_fields}
    customer_data['enter_reason'] = '销售释放'
    customer_data['claim_count'] = 0
    customer_data['last_owner_id'] = current_user_id or db_customer.get('owner_id')

    cols = ", ".join(f"`{k}`" for k in customer_data.keys())
    placeholders = ", ".join(f":{k}" for k in customer_data.keys())
    sql = text(f"INSERT INTO sea_customer ({cols}) VALUES ({placeholders})")
    db.execute(sql, customer_data)

    db.execute(text("DELETE FROM customer WHERE id = :id"), {"id": customer_id})
    db.commit()

    return customer_data


def import_customers(db: Session, customers: list[dict], create_by: int) -> dict:
    """批量导入客户"""
    success_count = 0
    fail_count = 0
    errors = []

    for idx, data in enumerate(customers):
        try:
            if data.get("credit_code"):
                existing = db.execute(
                    text("SELECT id FROM customer WHERE credit_code = :cc LIMIT 1"),
                    {"cc": data["credit_code"]}
                ).fetchone()
                if existing:
                    fail_count += 1
                    errors.append({"row": idx + 1, "error": "统一社会信用代码已存在"})
                    continue

            if data.get("company_name"):
                existing = db.execute(
                    text("SELECT id FROM customer WHERE company_name = :cn LIMIT 1"),
                    {"cn": data["company_name"]}
                ).fetchone()
                if existing:
                    fail_count += 1
                    errors.append({"row": idx + 1, "error": "企业名称已存在"})
                    continue

            data["create_by"] = create_by
            data["status"] = data.get("status", 1)
            cols = ", ".join(f"`{k}`" for k in data.keys())
            placeholders = ", ".join(f":{k}" for k in data.keys())
            sql = text(f"INSERT INTO customer ({cols}) VALUES ({placeholders})")
            db.execute(sql, data)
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
