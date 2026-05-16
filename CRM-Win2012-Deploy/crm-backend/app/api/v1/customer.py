from fastapi import APIRouter, Depends, HTTPException, status, Body
from sqlalchemy.orm import Session
from typing import Optional
from sqlalchemy import text
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.utils.raw_sql import (
    get_customer_by_id,
    get_customer_list,
    insert_customer,
    update_customer as raw_update_customer,
    delete_customer as raw_delete_customer,
    count_customers_by_status,
)
from app.schemas import (
    CustomerCreate, CustomerUpdate, CustomerResponse,
    Response, PageResponse
)

router = APIRouter(prefix="/api/customer", tags=["客户管理"])


@router.get("/list", response_model=dict)
def get_customer_list_api(
    page: int = 1,
    size: int = 20,
    keyword: Optional[str] = None,
    industry: Optional[str] = None,
    province: Optional[str] = None,
    city: Optional[str] = None,
    level: Optional[str] = None,
    source: Optional[str] = None,
    status: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取客户列表 - 使用原生SQL"""
    if current_user["role"] == "sales":
        owner_id = current_user["id"]
        if status is None:
            status = 1
    else:
        owner_id = None
    
    result = get_customer_list(
        db=db,
        page=page,
        page_size=size,
        keyword=keyword or "",
        owner_id=owner_id,
        status=status,
        level=level or "",
        sort_by="create_time",
        sort_order="desc"
    )
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "total": result["total"],
            "page": result["page"],
            "size": result["page_size"],
            "items": result["items"]
        }
    }


@router.get("/stats", response_model=dict)
def get_customer_stats(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取客户统计信息 - 使用原生SQL"""
    where_clause = ""
    params: dict = {}
    
    if current_user["role"] == "sales":
        where_clause = "WHERE owner_id = :owner_id"
        params["owner_id"] = current_user["id"]
    
    # 总数统计
    total_sql = f"SELECT COUNT(*) FROM customer {where_clause}"
    total = db.execute(text(total_sql), params).scalar()
    
    # 私有客户统计
    private_sql = f"SELECT COUNT(*) FROM customer {where_clause} AND status = 1"
    private_count = db.execute(text(private_sql.replace("AND", "WHERE" if not where_clause else " AND")), 
                               params).scalar() if where_clause else \
             db.execute(text("SELECT COUNT(*) FROM customer WHERE status = 1"), params).scalar()
    
    # 公海客户统计
    public_sql = f"SELECT COUNT(*) FROM customer {where_clause} AND status = 0"
    public_count = db.execute(text(public_sql.replace("AND", "WHERE" if not where_clause else " AND")), 
                              params).scalar() if where_clause else \
             db.execute(text("SELECT COUNT(*) FROM customer WHERE status = 0"), params).scalar()

    return {
        "code": 200,
        "message": "success",
        "data": {
            "total": total or 0,
            "private": private_count or 0,
            "public": public_count or 0
        }
    }


@router.post("/", response_model=dict)
def create_customer(
    customer: CustomerCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """创建客户 - 使用原生SQL"""
    customer_data = customer.dict(exclude_unset=True)
    customer_data["create_by"] = current_user["id"]
    
    new_customer_id = insert_customer(db, customer_data)
    
    new_customer = get_customer_by_id(db, new_customer_id)
    return {"code": 200, "message": "客户创建成功", "data": new_customer}


@router.get("/map", response_model=dict)
def get_customer_map(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取客户地图数据 - 使用原生SQL"""
    where_clause = ""
    params: dict = {}
    
    if current_user["role"] == "sales":
        where_clause = "WHERE owner_id = :owner_id AND status = 1"
        params["owner_id"] = current_user["id"]
    else:
        where_clause = "WHERE status = 1"
    
    sql = text(f"""
        SELECT id, company_name, province, city, level
        FROM customer
        {where_clause}
        LIMIT 1000
    """)
    
    results = db.execute(sql, params).fetchall()
    items = [dict(row._mapping) for row in results]
    
    return {
        "code": 200,
        "message": "success",
        "data": items
    }


@router.get("/lifecycle", response_model=dict)
def get_customer_lifecycle(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取客户生命周期统计"""
    params: dict = {"owner_id": current_user["id"]} if current_user["role"] == "sales" else {}
    
    where_clause = "WHERE owner_id = :owner_id" if current_user["role"] == "sales" else ""
    
    sql = text(f"""
        SELECT 
            DATE_FORMAT(create_time, '%Y-%m') as month,
            COUNT(*) as new_count
        FROM customer
        {where_clause}
        GROUP BY DATE_FORMAT(create_time, '%Y-%m')
        ORDER BY month DESC
        LIMIT 12
    """)
    
    results = db.execute(sql, params).fetchall()
    
    return {
        "code": 200,
        "message": "success",
        "data": [{"month": row[0], "new_count": row[1]} for row in results]
    }


@router.get("/report", response_model=dict)
def get_customer_report(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取客户统计报表"""
    params: dict = {"owner_id": current_user["id"]} if current_user["role"] == "sales" else {}
    
    where_clause = "WHERE owner_id = :owner_id" if current_user["role"] == "sales" else ""
    
    total_sql = text(f"SELECT COUNT(*) FROM customer {where_clause}")
    level_sql = text(f"SELECT level, COUNT(*) FROM customer {where_clause} GROUP BY level")
    source_sql = text(f"SELECT source, COUNT(*) FROM customer {where_clause} GROUP BY source")
    
    total = db.execute(total_sql, params).scalar() or 0
    level_data = db.execute(level_sql, params).fetchall()
    source_data = db.execute(source_sql, params).fetchall()
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "total": total,
            "by_level": [{"level": row[0] or "未分类", "count": row[1]} for row in level_data],
            "by_source": [{"source": row[0] or "未知", "count": row[1]} for row in source_data]
        }
    }


@router.post("/merge", response_model=dict)
def merge_customers(
    primary_id: int = Body(...),
    secondary_id: int = Body(...),
    remark: str = Body(""),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """合并两个客户 - 使用原生SQL"""
    if primary_id == secondary_id:
        raise HTTPException(status_code=400, detail="不能合并同一个客户")

    primary = get_customer_by_id(db, primary_id)
    secondary = get_customer_by_id(db, secondary_id)

    if not primary or not secondary:
        raise HTTPException(status_code=404, detail="客户不存在")

    try:
        # 更新关联表的customer_id
        tables_to_update = ["opportunity", "contract", "delivery", "follow_up", "renewal"]
        for table in tables_to_update:
            try:
                update_sql = text(f"UPDATE {table} SET customer_id = :pid WHERE customer_id = :sid")
                db.execute(update_sql, {"pid": primary_id, "sid": secondary_id})
            except Exception:
                pass  # 表可能不存在或没有customer_id列

        # 删除次客户
        raw_delete_customer(db, secondary_id)

        db.commit()
        return {
            "code": 200,
            "message": f"已将「{secondary['company_name']}」合并到「{primary['company_name']}」",
            "data": {"primary_id": primary_id, "secondary_id": secondary_id}
        }
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="客户合并失败，请稍后重试或联系管理员")


@router.get("/introducer-stats", response_model=dict)
def get_introducer_stats(
    year: Optional[int] = None,
    month: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取介绍人业绩统计 - 使用原生SQL"""
    conditions = [
        "introducer IS NOT NULL",
        "introducer != ''"
    ]
    params: dict = {}
    
    if year:
        conditions.append("EXTRACT(YEAR FROM create_time) = :year")
        params["year"] = year
    if month:
        conditions.append("EXTRACT(MONTH FROM create_time) = :month")
        params["month"] = month
    
    where_clause = " WHERE " + " AND ".join(conditions)
    
    sql = f"""
        SELECT 
            introducer,
            COUNT(*) as customer_count,
            COALESCE(SUM(CAST(annual_revenue AS FLOAT)), 0) as total_revenue
        FROM customer
        {where_clause}
        GROUP BY introducer
        ORDER BY customer_count DESC
    """
    
    results = db.execute(text(sql), params).fetchall()
    
    stats = []
    for row in results:
        stats.append({
            "introducer": row[0] or "未知",
            "customer_count": row[1],
            "total_revenue": float(row[2] or 0)
        })

    return {
        "code": 200,
        "message": "success",
        "data": {
            "total_introducers": len(stats),
            "stats": stats
        }
    }


@router.get("/{customer_id}", response_model=dict)
def get_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取客户详情 - 使用原生SQL"""
    customer = get_customer_by_id(db, customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="客户不存在")
    return {"code": 200, "message": "success", "data": customer}


@router.put("/{customer_id}", response_model=dict)
def update_customer(
    customer_id: int,
    customer: CustomerUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """更新客户 - 使用原生SQL"""
    update_data = customer.dict(exclude_unset=True)
    success = raw_update_customer(db, customer_id, update_data)
    if not success:
        raise HTTPException(status_code=404, detail="客户不存在")
    
    updated_customer = get_customer_by_id(db, customer_id)
    return {"code": 200, "message": "客户信息更新成功", "data": updated_customer}


@router.delete("/{customer_id}", response_model=dict)
def delete_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """删除客户 - 使用原生SQL"""
    success = raw_delete_customer(db, customer_id)
    if not success:
        raise HTTPException(status_code=404, detail="客户不存在")
    return {"code": 200, "message": "客户删除成功"}


@router.post("/{customer_id}/release", response_model=dict)
def release_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """释放客户到公海 - 使用原生SQL"""
    try:
        # 1. 查询原客户数据
        customer = get_customer_by_id(db, customer_id)
        if not customer:
            raise HTTPException(status_code=404, detail="客户不存在")
        
        # 2. 插入到公海表
        sea_data = {
            k: v for k, v in customer.items() 
            if k not in ["id", "create_time", "update_time"] and v is not None
        }
        sea_data["released_by"] = current_user["id"]
        sea_data["released_at"] = datetime.now()
        
        insert_sea_sql = text("""
            INSERT INTO sea_customer (
                company_name, contact_person, phone, email, address, province, city,
                industry, company_type, legal_person, registered_capital, credit_code,
                source, level, status, owner_id, tags, remark, website, fax,
                wechat, qq, introducer, annual_revenue, employee_count,
                next_contact_date, last_contact_date, contact_frequency,
                create_by, released_by, released_at
            )
            VALUES (
                :company_name, :contact_person, :phone, :email, :address, :province, :city,
                :industry, :company_type, :legal_person, :registered_capital, :credit_code,
                :source, :level, :status, :owner_id, :tags, :remark, :website, :fax,
                :wechat, :qq, :introducer, :annual_revenue, :employee_count,
                :next_contact_date, :last_contact_date, :contact_frequency,
                :create_by, :released_by, :released_at
            )
        """)
        db.execute(insert_sea_sql, sea_data)
        
        # 3. 删除原客户记录
        raw_delete_customer(db, customer_id)
        
        db.commit()
        
        return {"code": 200, "message": "已释放到公海", "data": sea_data}
        
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="客户释放到公海失败，请稍后重试或联系管理员")


@router.post("/{customer_id}/to-opportunity", response_model=dict)
def customer_to_opportunity(
    customer_id: int,
    data: Optional[dict] = Body(default=None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """客户快速转商机 - 使用原生SQL"""
    customer = get_customer_by_id(db, customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="客户不存在")

    opp_data = data or {}
    opp_name = opp_data.get("name") or (customer.get('company_name', '') + '商机')
    amount = opp_data.get("amount")
    stage = opp_data.get("stage", "需求确认")
    probability_map = {"需求确认": 20, "方案报价": 40, "谈判审核": 60, "赢单": 100, "输单": 0}
    probability = opp_data.get("probability", probability_map.get(stage, 20))
    expected_close_date = opp_data.get("expected_close_date")
    product_info = opp_data.get("product_info", "")
    remark = opp_data.get("remark", '来源: 客户转化\n行业: ' + str(customer.get('industry', '')) + '\n联系人: ' + str(customer.get('contact_person', '')) + '\n电话: ' + str(customer.get('phone', '')))

    now = datetime.now()

    insert_sql = text("""
        INSERT INTO opportunity (name, customer_id, amount, stage, probability,
            expected_close_date, owner_id, product_info, remark, status, create_time, update_time)
        VALUES (:name, :cid, :amount, :stage, :prob, :close_date, :oid, :prod, :remark, 0, :now, :now)
    """)
    result = db.execute(insert_sql, {
        "name": opp_name,
        "cid": customer_id,
        "amount": amount,
        "stage": stage,
        "prob": probability,
        "close_date": expected_close_date,
        "oid": current_user["id"],
        "prod": product_info,
        "remark": remark,
        "now": now
    })
    db.commit()

    new_opp = db.execute(text("SELECT * FROM opportunity ORDER BY id DESC LIMIT 1")).fetchone()
    return {
        "code": 200,
        "message": "转商机成功",
        "data": dict(new_opp._mapping)
    }
