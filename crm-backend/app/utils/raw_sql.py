from sqlalchemy import text
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
from sqlalchemy.orm import Session


def execute_raw_query(db: Session, sql: str, params: Dict[str, Any] = None) -> Optional[Dict]:
    """
    执行原生SQL查询，返回单条记录字典

    Args:
        db: SQLAlchemy会话
        sql: SQL语句（使用:param占位符）
        params: 参数字典

    Returns:
        字典格式的记录，未找到返回None
    """
    result = db.execute(text(sql), params or {})
    row = result.fetchone()
    if row:
        return dict(row._mapping)
    return None


def execute_raw_queries(db: Session, sql: str, params: Dict[str, Any] = None) -> List[Dict]:
    """
    执行原生SQL查询，返回多条记录列表

    Args:
        db: SQLAlchemy会话
        sql: SQL语句
        params: 参数字典

    Returns:
        字典列表
    """
    result = db.execute(text(sql), params or {})
    return [dict(row._mapping) for row in result.fetchall()]


def get_customer_by_id(db: Session, customer_id: int) -> Optional[Dict]:
    """根据ID获取客户信息（原生SQL版本）"""
    sql = "SELECT * FROM customer WHERE id = :id"
    return execute_raw_query(db, sql, {"id": customer_id})


def get_customer_list(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    keyword: str = "",
    owner_id: int = None,
    status: int = None,
    level: str = None,
    sort_by: str = "create_time",
    sort_order: str = "desc"
) -> Dict[str, Any]:
    """
    获取客户列表（原生SQL版本，支持分页和筛选）

    返回格式:
    {
        "items": [...],
        "total": 100,
        "page": 1,
        "page_size": 20,
        "total_pages": 5
    }
    """
    conditions = []
    params: Dict[str, Any] = {}

    if keyword:
        conditions.append("(company_name LIKE :keyword OR contact_person LIKE :keyword OR phone LIKE :keyword)")
        params["keyword"] = "%" + keyword + "%"

    if owner_id is not None:
        conditions.append("owner_id = :owner_id")
        params["owner_id"] = owner_id

    if status is not None:
        conditions.append("status = :status")
        params["status"] = status

    if level:
        conditions.append("level = :level")
        params["level"] = level

    where_clause = " AND ".join(conditions) if conditions else "1=1"

    count_sql = f"SELECT COUNT(*) as total FROM customer WHERE {where_clause}"
    count_result = db.execute(text(count_sql), params)
    total = count_result.scalar()

    offset = (page - 1) * page_size

    data_sql = f"""
        SELECT * FROM customer
        WHERE {where_clause}
        ORDER BY {sort_by} {sort_order}
        LIMIT :limit OFFSET :offset
    """
    params["limit"] = page_size
    params["offset"] = offset

    data_result = db.execute(text(data_sql), params)
    data = [dict(row._mapping) for row in data_result.fetchall()]

    total_pages = (total + page_size - 1) // page_size if total > 0 else 0

    return {
        "items": data,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages
    }


def insert_customer(db: Session, customer_data: Dict[str, Any]) -> int:
    """
    插入客户记录（必须显式传入时间字段）

    重要：ORM的default=datetime.now对原生SQL无效！
    """
    now = datetime.now()
    customer_data["create_time"] = now
    customer_data["update_time"] = now

    columns = [k for k in customer_data.keys() if k != "id"]
    placeholders = ":" + ", :".join(columns)
    col_names = ", ".join(columns)

    sql = f"INSERT INTO customer ({col_names}) VALUES ({placeholders})"

    result = db.execute(text(sql), customer_data)
    db.commit()

    return result.lastrowid


def update_customer(db: Session, customer_id: int, update_data: Dict[str, Any]) -> bool:
    """更新客户记录（必须显式传入update_time）"""
    update_data["update_time"] = datetime.now()
    update_data["id"] = customer_id

    set_clause = ", ".join([f"{k} = :{k}" for k in update_data.keys()])

    sql = f"UPDATE customer SET {set_clause} WHERE id = :id"

    result = db.execute(text(sql), update_data)
    db.commit()

    return result.rowcount > 0


def delete_customer(db: Session, customer_id: int) -> bool:
    """删除客户记录"""
    sql = "DELETE FROM customer WHERE id = :id"
    result = db.execute(text(sql), {"id": customer_id})
    db.commit()

    return result.rowcount > 0


def count_customers_by_status(db: Session) -> List[Dict]:
    """按状态统计客户数量"""
    sql = "SELECT status, COUNT(*) as count FROM customer GROUP BY status"
    return execute_raw_queries(db, sql)


def get_recent_customers(db: Session, limit: int = 10, owner_id: int = None) -> List[Dict]:
    """获取最近联系的客户"""
    params: Dict[str, Any] = {"limit": limit}
    where_clause = ""

    if owner_id:
        where_clause = "WHERE owner_id = :owner_id"
        params["owner_id"] = owner_id

    sql = f"SELECT * FROM customer {where_clause} ORDER BY update_time DESC LIMIT :limit"
    return execute_raw_queries(db, sql, params)


# ========== 公海客户相关函数 ==========

def get_sea_customer_list(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    keyword: str = "",
    sort_by: str = "create_time",
    sort_order: str = "desc"
) -> Dict[str, Any]:
    """获取公海客户列表"""
    conditions = []
    params: Dict[str, Any] = {}

    if keyword:
        conditions.append("(company_name LIKE :keyword OR contact_person LIKE :keyword)")
        params["keyword"] = "%" + keyword + "%"

    where_clause = " AND ".join(conditions) if conditions else "1=1"

    count_sql = f"SELECT COUNT(*) as total FROM sea_customer WHERE {where_clause}"
    total = db.execute(text(count_sql), params).scalar()

    offset = (page - 1) * page_size
    data_sql = f"""
        SELECT * FROM sea_customer
        WHERE {where_clause}
        ORDER BY {sort_by} {sort_order}
        LIMIT :limit OFFSET :offset
    """
    params["limit"] = page_size
    params["offset"] = offset

    data = [dict(row._mapping) for row in db.execute(text(data_sql), params).fetchall()]

    return {
        "items": data,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size if total > 0 else 0
    }


def claim_sea_customer(db: Session, sea_customer_id: int, new_owner_id: int) -> Tuple[bool, Optional[int]]:
    """
    从公海领取客户到私有池

    Returns:
        (success, new_customer_id_or_None)
    """
    sea_customer = execute_raw_query(db, "SELECT * FROM sea_customer WHERE id = :id", {"id": sea_customer_id})
    if not sea_customer:
        return False, None

    customer_data = {
        k: v for k, v in sea_customer.items()
        if k not in ["id", "create_time", "update_time"] and v is not None
    }
    customer_data["owner_id"] = new_owner_id
    customer_data["status"] = 1

    try:
        new_customer_id = insert_customer(db, customer_data)

        db.execute(text("DELETE FROM sea_customer WHERE id = :id"), {"id": sea_customer_id})
        db.commit()

        return True, new_customer_id
    except Exception as e:
        db.rollback()
        raise e
