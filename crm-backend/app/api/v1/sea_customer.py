from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Optional
import logging

from app.core.database import get_db
from app.core.security import get_current_user

logger = logging.getLogger(__name__)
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
    """获取公海客户列表 - 使用原生SQL避免AmbiguousColumnError"""
    where_conditions = []
    params: dict = {}

    if keyword:
        where_conditions.append("(company_name LIKE :kw OR phone LIKE :kw)")
        params["kw"] = f"%{keyword}%"
    if industry:
        where_conditions.append("industry = :industry")
        params["industry"] = industry
    if level:
        where_conditions.append("`level` = :level")
        params["level"] = level
    if year:
        where_conditions.append("EXTRACT(YEAR FROM create_time) = :year")
        params["year"] = year
    if month:
        where_conditions.append("EXTRACT(MONTH FROM establish_date) = :month")
        params["month"] = month

    where_sql = " AND ".join(where_conditions) if where_conditions else "1=1"

    logger.info(f"[公海筛选] 条件: year={year}, month={month}, keyword={keyword}, industry={industry}, level={level}")

    total = db.execute(text(f"SELECT COUNT(*) FROM sea_customer WHERE {where_sql}"), params).scalar()

    offset = (page - 1) * size
    params["limit"] = size
    params["offset"] = offset
    rows = db.execute(
        text(f"SELECT * FROM sea_customer WHERE {where_sql} ORDER BY create_time DESC LIMIT :limit OFFSET :offset"),
        params
    ).fetchall()
    items = [dict(row._mapping) for row in rows]

    return {
        "code": 200,
        "message": "success",
        "data": {
            "total": total,
            "page": page,
            "size": size,
            "items": items
        }
    }


@router.post("/{sea_customer_id}/claim", response_model=dict)
def claim_sea_customer(
    sea_customer_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    row = db.execute(text("SELECT * FROM sea_customer WHERE id = :id LIMIT 1"), {"id": sea_customer_id}).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="公海客户不存在")
    sea_data = dict(row._mapping)

    if sea_data.get("credit_code"):
        result = db.execute(text("SELECT id, company_name FROM customer WHERE credit_code = :cc LIMIT 1"), {"cc": sea_data["credit_code"]}).fetchone()
        if result:
            raise HTTPException(status_code=400, detail="该客户已存在于我的客户中，不能重复领取")

    customer_fields = [
        'company_name', 'business_status', 'legal_person', 'registered_capital', 'paid_capital',
        'establish_date', 'approval_date', 'business_period', 'province', 'city', 'district',
        'phone', 'additional_phones', 'email', 'additional_emails', 'credit_code', 'tax_id',
        'business_reg_no', 'org_code', 'insured_count', 'company_type', 'industry',
        'former_name', 'address', 'annual_report_address', 'website', 'business_scope',
        'store_name', 'is_chain', 'contact_person', 'level', 'source', 'tags'
    ]
    cust_data = {f: sea_data.get(f) for f in customer_fields}
    cust_data["source"] = "公海领取"
    cust_data["status"] = 1
    cust_data["owner_id"] = current_user["id"]
    cust_data["create_by"] = current_user["id"]

    cols = ", ".join(f"`{k}`" for k in cust_data.keys())
    placeholders = ", ".join(f":{k}" for k in cust_data.keys())
    db.execute(text(f"INSERT INTO customer ({cols}) VALUES ({placeholders})"), cust_data)

    db.execute(text("DELETE FROM sea_customer WHERE id = :id"), {"id": sea_customer_id})
    db.commit()

    new_cust = db.execute(text("SELECT * FROM customer ORDER BY id DESC LIMIT 1")).fetchone()
    return {"code": 200, "message": "领取成功", "data": dict(new_cust._mapping)}


@router.get("/stats", response_model=dict)
def get_sea_customer_stats(
    year: Optional[int] = None,
    month: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取公海客户统计数据 - 使用原生SQL"""
    where_conditions = []
    params: dict = {}

    if year:
        where_conditions.append("EXTRACT(YEAR FROM create_time) = :year")
        params["year"] = year
    if month:
        where_conditions.append("EXTRACT(MONTH FROM create_time) = :month")
        params["month"] = month

    where_sql = " AND ".join(where_conditions) if where_conditions else "1=1"

    total = db.execute(text(f"SELECT COUNT(*) FROM sea_customer WHERE {where_sql}"), params).scalar()

    industry_rows = db.execute(text(f"SELECT industry, COUNT(*) as cnt FROM sea_customer GROUP BY industry")).fetchall()
    level_rows = db.execute(text(f"SELECT `level`, COUNT(*) as cnt FROM sea_customer GROUP BY `level`")).fetchall()

    from datetime import datetime, timedelta
    recent_7_days = datetime.now() - timedelta(days=7)
    recent_count = db.execute(
        text("SELECT COUNT(*) FROM sea_customer WHERE create_time >= :recent"),
        {"recent": recent_7_days}
    ).scalar()

    return {
        "code": 200,
        "message": "success",
        "data": {
            "total": total,
            "recent_7_days": recent_count,
            "by_industry": [{"name": r[0] or "未分类", "value": r[1]} for r in industry_rows],
            "by_level": [{"name": r[0] or "未设置", "value": r[1]} for r in level_rows]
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

    customer_fields = [
        'company_name', 'business_status', 'legal_person', 'registered_capital', 'paid_capital',
        'establish_date', 'approval_date', 'business_period', 'province', 'city', 'district',
        'phone', 'additional_phones', 'email', 'additional_emails', 'credit_code', 'tax_id',
        'business_reg_no', 'org_code', 'insured_count', 'company_type', 'industry',
        'former_name', 'address', 'annual_report_address', 'website', 'business_scope',
        'store_name', 'is_chain', 'contact_person', 'level', 'source', 'tags'
    ]

    for sea_id in customer_ids:
        try:
            row = db.execute(text("SELECT * FROM sea_customer WHERE id = :id LIMIT 1"), {"id": sea_id}).fetchone()
            if not row:
                failed_list.append({"id": sea_id, "reason": "不存在"})
                continue
            sea_data = dict(row._mapping)

            if sea_data.get("credit_code"):
                result = db.execute(text("SELECT id, company_name FROM customer WHERE credit_code = :cc LIMIT 1"), {"cc": sea_data["credit_code"]}).fetchone()
                if result:
                    failed_list.append({"id": sea_id, "name": sea_data["company_name"], "reason": f"已存在客户({result[1]})"})
                    continue

            cust_data = {f: sea_data.get(f) for f in customer_fields}
            cust_data["source"] = "公海领取"
            cust_data["status"] = 1
            cust_data["owner_id"] = current_user["id"]
            cust_data["create_by"] = current_user["id"]

            cols = ", ".join(f"`{k}`" for k in cust_data.keys())
            placeholders = ", ".join(f":{k}" for k in cust_data.keys())
            db.execute(text(f"INSERT INTO customer ({cols}) VALUES ({placeholders})"), cust_data)

            db.execute(text("DELETE FROM sea_customer WHERE id = :id"), {"id": sea_id})
            claimed_count += 1

        except Exception:
            logger.error(f"批量领取公海客户ID {sea_id} 失败", exc_info=True)
            failed_list.append({"id": sea_id, "reason": "领取失败，请稍后重试"})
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
