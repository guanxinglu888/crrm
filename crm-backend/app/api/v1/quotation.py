import logging
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date, datetime
from sqlalchemy import text

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import Quotation, QuotationItem, Contract
from app.schemas import QuotationCreate, QuotationUpdate, QuotationItemCreate, QuotationItemUpdate
from app.services import workflow_service

router = APIRouter(prefix="/api/quotation", tags=["报价管理"])

logger = logging.getLogger(__name__)


def _check_quotation_owner(quotation, current_user):
    if current_user["role"] not in ["admin", "sales_manager"] and quotation.owner_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="权限不足，只能操作自己的报价单")


def _escape_like(keyword):
    return keyword.replace('%', '\\%').replace('_', '\\_')


@router.get("/list", response_model=dict)
def get_quotation_list(
    page: int = 1, size: int = 20, keyword: Optional[str] = None,
    status: Optional[int] = None, customer_id: Optional[int] = None,
    db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)
):
    # 构建WHERE条件
    conditions = []
    params = {}
    
    if keyword:
        escaped = _escape_like(keyword)
        conditions.append("(quotation_no LIKE :keyword OR remark LIKE :keyword)")
        params["keyword"] = f"%{escaped}%"
    
    if status is not None:
        conditions.append("status = :status")
        params["status"] = status
    
    if customer_id:
        conditions.append("customer_id = :customer_id")
        params["customer_id"] = customer_id
    
    if current_user["role"] == "sales":
        conditions.append("owner_id = :owner_id")
        params["owner_id"] = current_user["id"]
    
    where_clause = " AND ".join(conditions) if conditions else "1=1"
    
    # 查询总数
    count_sql = text(f"SELECT COUNT(*) FROM quotation WHERE {where_clause}")
    count_result = db.execute(count_sql, params)
    total = count_result.fetchone()[0]
    
    # 查询列表
    offset = (page - 1) * size
    list_sql = text(f"SELECT * FROM quotation WHERE {where_clause} ORDER BY create_time DESC LIMIT :limit OFFSET :offset")
    params["limit"] = size
    params["offset"] = offset
    
    list_result = db.execute(list_sql, params)
    rows = list_result.fetchall()
    
    # 转换为字典
    items = []
    for row in rows:
        item = dict(row._mapping)
        # 添加兼容字段
        item['customer_name'] = ''
        item['creator_name'] = ''
        item['owner_id'] = item.get('owner_id')
        item['final_amount'] = item.get('final_amount') or item.get('total_amount')
        item['deal_amount'] = item.get('final_amount') or item.get('total_amount')
        item['deleted'] = 0
        item['quotation_title'] = ''
        item['contract_id'] = None
        item['contact_person'] = ''
        items.append(item)
    
    return {"code": 200, "message": "success", "data": {"total": total, "page": page, "size": size, "items": items}}


@router.get("/stats", response_model=dict)
def get_quotation_stats(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    from sqlalchemy import func
    query = db.query(Quotation)
    if current_user["role"] == "sales":
        query = query.filter(Quotation.owner_id == current_user["id"])
    total = query.count()
    draft = query.filter(Quotation.status == 0).count()
    sent = query.filter(Quotation.status == 1).count()
    accepted = query.filter(Quotation.status == 2).count()
    rejected = query.filter(Quotation.status == 3).count()
    expired = query.filter(Quotation.status == 4).count()
    total_amount = query.with_entities(func.sum(Quotation.total_amount)).scalar() or 0
    final_amount = query.filter(Quotation.status == 2).with_entities(func.sum(Quotation.final_amount)).scalar() or 0
    return {"code": 200, "message": "success", "data": {"total": total, "draft": draft, "sent": sent, "accepted": accepted, "rejected": rejected, "expired": expired, "total_amount": float(total_amount), "final_amount": float(final_amount)}}


@router.post("/item", response_model=dict)
def create_quotation_item(item: QuotationItemCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    new_item = QuotationItem(**item.model_dump())
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return {"code": 200, "message": "创建成功", "data": new_item.to_dict()}


@router.put("/item/{item_id}", response_model=dict)
def update_quotation_item(item_id: int, item: QuotationItemUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_item = db.query(QuotationItem).filter(QuotationItem.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="报价明细不存在")
    update_data = item.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_item, field, value)
    db.commit()
    db.refresh(db_item)
    return {"code": 200, "message": "更新成功", "data": db_item.to_dict()}


@router.post("/create-from-opportunity", response_model=dict)
def create_quotation_from_opportunity(
    data: dict = Body(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    opportunity_id = data.get("opportunity_id")
    if not opportunity_id:
        raise HTTPException(status_code=422, detail="opportunity_id 必填")
    valid_until = data.get("valid_until")
    remark = data.get("remark")
    now = datetime.now()
    opp_row = db.execute(text("SELECT * FROM opportunity WHERE id = :id LIMIT 1"), {"id": opportunity_id}).fetchone()
    if not opp_row:
        raise HTTPException(status_code=404, detail="商机不存在")
    opp_data = dict(opp_row._mapping)

    cust_row = db.execute(text("SELECT company_name FROM customer WHERE id = :id LIMIT 1"), {"id": opp_data.get("customer_id")}).fetchone()
    customer_name = cust_row[0] if cust_row else ""

    from app.services.code_generator import CodeGenerator
    quotation_no = CodeGenerator.generate(db, "quotation")

    insert_q_sql = text("""
        INSERT INTO quotation (quotation_no, customer_id, customer_name, total_amount,
            final_amount, valid_until, remark, owner_id, status, opportunity_id,
            create_time, update_time)
        VALUES (:qno, :cid, :cname, :total, :final, :valid, :remark, :oid, 0, :opp_id, :now, :now)
    """)
    db.execute(insert_q_sql, {
        "qno": quotation_no,
        "cid": opp_data["customer_id"],
        "cname": customer_name,
        "total": opp_data.get("amount"),
        "final": opp_data.get("amount"),
        "valid": valid_until,
        "remark": remark or ("来源于商机: " + (opp_data.get("name") or "")),
        "oid": current_user["id"],
        "opp_id": opportunity_id,
        "now": now
    })
    db.flush()

    new_q_row = db.execute(text("SELECT * FROM quotation ORDER BY id DESC LIMIT 1")).fetchone()
    q_id = new_q_row[0]

    if opp_data.get("product_info"):
        prod_row = db.execute(
            text("SELECT id FROM product WHERE name = :name LIMIT 1"),
            {"name": opp_data["product_info"]}
        ).fetchone()
        product_id = prod_row[0] if prod_row else None

        if product_id:
            item_sql = text("""
                INSERT INTO quotation_item (quotation_id, product_id, product_name, quantity, unit_price, subtotal, remark)
                VALUES (:qid, :pid, :pname, 1, :uprice, :sub, :rem)
            """)
            db.execute(item_sql, {
                "qid": q_id,
                "pid": product_id,
                "pname": opp_data["product_info"],
                "uprice": opp_data.get("amount"),
                "sub": opp_data.get("amount"),
                "rem": remark or ("来源于商机: " + (opp_data.get("name") or ""))
            })
        else:
            item_sql = text("""
                INSERT INTO quotation_item (quotation_id, product_name, quantity, unit_price, subtotal, remark)
                VALUES (:qid, :pname, 1, :uprice, :sub, :rem)
            """)
            db.execute(item_sql, {
                "qid": q_id,
                "pname": opp_data["product_info"],
                "uprice": opp_data.get("amount"),
                "sub": opp_data.get("amount"),
                "rem": remark or ("来源于商机: " + (opp_data.get("name") or ""))
            })

    db.commit()

    result_row = db.execute(text("SELECT * FROM quotation WHERE id = :id LIMIT 1"), {"id": q_id}).fetchone()
    return {"code": 200, "message": "报价单生成成功", "data": dict(result_row._mapping)}


@router.get("/{quotation_id}", response_model=dict)
def get_quotation_detail(quotation_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    quotation = db.query(Quotation).filter(Quotation.id == quotation_id).first()
    if not quotation:
        raise HTTPException(status_code=404, detail="报价单不存在")
    _check_quotation_owner(quotation, current_user)
    result = quotation.to_dict()
    items = db.query(QuotationItem).filter(QuotationItem.quotation_id == quotation_id).all()
    result["items"] = [item.to_dict() for item in items]
    return {"code": 200, "message": "success", "data": result}


@router.post("/", response_model=dict)
def create_quotation(data: dict = Body(...), db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    logger.info("[报价创建] 收到请求")
    try:
        items_data = data.get("items") or []
        logger.info("[报价创建] items 数量: %d", len(items_data))
        
        quotation_no = f"BJ{datetime.now().strftime('%Y%m%d%H%M%S')}"
        logger.info("[报价创建] 报价编号: %s", quotation_no)
        
        now = datetime.now()
        
        status = data.get("status", 0) or 0
        
        valid_until = data.get("valid_until")
        if valid_until and isinstance(valid_until, str):
            try:
                valid_until = date.fromisoformat(valid_until)
            except (ValueError, TypeError):
                valid_until = None
        
        subtotal = data.get("subtotal", 0) or 0
        discount_amount = data.get("discount_amount", 0) or 0
        total_amount = data.get("total_amount", 0) or 0
        deal_amount = data.get("deal_amount", total_amount) or total_amount
        
        logger.info("[报价创建] 执行插入...")
        
        result = db.execute(
            text("""
                INSERT INTO quotation (
                    quotation_no, customer_id, opportunity_id,
                    total_amount, discount_amount,
                    valid_until, status, remark,
                    owner_id, quotation_title, contact_person,
                    subtotal, deal_amount,
                    create_time, update_time
                ) VALUES (
                    :quotation_no, :customer_id, :opportunity_id,
                    :total_amount, :discount_amount,
                    :valid_until, :status, :remark,
                    :owner_id, :quotation_title, :contact_person,
                    :subtotal, :deal_amount,
                    :now, :now
                )
            """),
            {
                "quotation_no": quotation_no,
                "customer_id": data.get("customer_id"),
                "opportunity_id": data.get("opportunity_id"),
                "total_amount": total_amount,
                "discount_amount": discount_amount,
                "valid_until": valid_until,
                "status": status,
                "remark": data.get("remark") or "",
                "owner_id": current_user.get("id"),
                "quotation_title": data.get("quotation_name") or data.get("quotation_no") or "",
                "contact_person": data.get("contact_person") or "",
                "subtotal": subtotal,
                "deal_amount": deal_amount,
                "now": now,
            }
        )
        db.flush()
        quotation_id = result.lastrowid
        logger.info("[报价创建] 主表ID: %d", quotation_id)
        
        for idx, item_data in enumerate(items_data):
            db.execute(
                text("""
                    INSERT INTO quotation_item (
                        quotation_id, product_id, product_name,
                        quantity, unit_price, subtotal
                    ) VALUES (
                        :qid, :pid, :pname, :qty, :uprice, :sub
                    )
                """),
                {
                    "qid": quotation_id,
                    "pid": item_data.get("product_id"),
                    "pname": item_data.get("product_name", ""),
                    "qty": item_data.get("quantity", 1) or 1,
                    "uprice": item_data.get("unit_price", 0) or 0,
                    "sub": item_data.get("subtotal", 0) or 0,
                }
            )
        
        db.commit()
        
        row = db.execute(
            text("SELECT * FROM quotation WHERE id = :id"),
            {"id": quotation_id}
        ).fetchone()
        
        logger.info("[报价创建] 成功!")
        return {"code": 200, "message": "报价单创建成功", "data": dict(row._mapping) if row else {}}
    except Exception as e:
        logger.error("[报价创建] 异常: %s", e, exc_info=True)
        db.rollback()
        raise HTTPException(status_code=500, detail="报价单创建失败，请稍后重试或联系管理员")


@router.put("/{quotation_id}", response_model=dict)
def update_quotation(quotation_id: int, data: dict = Body(...), db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    from datetime import datetime, date as date_type
    db_quotation = db.query(Quotation).filter(Quotation.id == quotation_id).first()
    if not db_quotation:
        raise HTTPException(status_code=404, detail="报价单不存在")
    _check_quotation_owner(db_quotation, current_user)
    
    # 白名单：只允许 Quotation 模型存在的字段
    allowed_keys = {
        "quotation_title", "customer_id", "opportunity_id", "contact_person",
        "total_amount", "subtotal", "discount", "discount_amount", "deal_amount",
        "final_amount", "valid_until", "remark", "status"
    }
    
    # 字段映射：前端字段名 -> 数据库字段名
    field_mapping = {
        "quotation_name": "quotation_title",
    }
    
    update_data = {}
    for k, v in data.items():
        if k in allowed_keys and v is not None:
            update_data[k] = v
        elif k in field_mapping and v is not None:
            mapped_key = field_mapping[k]
            if mapped_key in allowed_keys:
                update_data[mapped_key] = v
    
    # 特殊处理 valid_until：将字符串 'YYYY-MM-DD' 转换为 date 对象
    if update_data.get("valid_until") and isinstance(update_data["valid_until"], str):
        try:
            update_data["valid_until"] = date_type.fromisoformat(update_data["valid_until"])
        except (ValueError, TypeError) as e:
            logging.warning(f"valid_until 日期转换失败: {e}")
    
    for field, value in update_data.items():
        setattr(db_quotation, field, value)
    db_quotation.update_time = datetime.now()
    db.commit()
    db.refresh(db_quotation)
    return {"code": 200, "message": "更新成功", "data": db_quotation.to_dict()}


@router.delete("/{quotation_id}", response_model=dict)
def delete_quotation(quotation_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    quotation = db.query(Quotation).filter(Quotation.id == quotation_id).first()
    if not quotation:
        raise HTTPException(status_code=404, detail="报价单不存在")
    _check_quotation_owner(quotation, current_user)
    if quotation.status not in [0, 3]:
        raise HTTPException(status_code=400, detail="只能删除草稿或已拒绝的报价单")
    db.query(QuotationItem).filter(QuotationItem.quotation_id == quotation_id).delete()
    db.delete(quotation)
    db.commit()
    return {"code": 200, "message": "删除成功"}


@router.post("/{quotation_id}/send", response_model=dict)
def send_quotation(quotation_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    quotation = db.query(Quotation).filter(Quotation.id == quotation_id).first()
    if not quotation:
        raise HTTPException(status_code=404, detail="报价单不存在")
    _check_quotation_owner(quotation, current_user)
    if quotation.status != 0:
        raise HTTPException(status_code=400, detail="只能发送草稿状态的报价单")
    quotation.status = 1
    db.commit()
    return {"code": 200, "message": "报价单已发送"}


@router.post("/{quotation_id}/accept", response_model=dict)
def accept_quotation(quotation_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    quotation = db.query(Quotation).filter(Quotation.id == quotation_id).first()
    if not quotation:
        raise HTTPException(status_code=404, detail="报价单不存在")
    _check_quotation_owner(quotation, current_user)
    if quotation.status != 1:
        raise HTTPException(status_code=400, detail="只能接受已发送状态的报价单")
    quotation.status = 2
    contract = workflow_service.create_contract_from_quotation(db, quotation, current_user["id"])
    quotation.contract_id = contract.id
    db.commit()
    return {"code": 200, "message": "报价单已接受,合同已自动创建", "data": {"quotation": quotation.to_dict(), "contract": contract.to_dict()}}


@router.post("/{quotation_id}/reject", response_model=dict)
def reject_quotation(quotation_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    quotation = db.query(Quotation).filter(Quotation.id == quotation_id).first()
    if not quotation:
        raise HTTPException(status_code=404, detail="报价单不存在")
    _check_quotation_owner(quotation, current_user)
    if quotation.status != 1:
        raise HTTPException(status_code=400, detail="只能拒绝已发送状态的报价单")
    quotation.status = 3
    db.commit()
    return {"code": 200, "message": "报价单已拒绝"}


@router.delete("/item/{item_id}", response_model=dict)
def delete_quotation_item(item_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    item = db.query(QuotationItem).filter(QuotationItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="报价明细不存在")
    db.delete(item)
    db.commit()
    return {"code": 200, "message": "删除成功"}


@router.post("/{quotation_id}/submit-approval", response_model=dict)
def submit_quotation_approval(quotation_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    quotation = db.query(Quotation).filter(Quotation.id == quotation_id).first()
    if not quotation:
        raise HTTPException(status_code=404, detail="报价单不存在")
    _check_quotation_owner(quotation, current_user)
    if quotation.status != 0:
        raise HTTPException(status_code=400, detail="只有草稿状态的报价单可以提交审批")
    quotation.status = 5
    quotation.remark = (quotation.remark or "") + f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M')}] 提交审批"
    db.commit()
    return {"code": 200, "message": "已提交审批", "data": quotation.to_dict()}


@router.get("/{quotation_id}/versions", response_model=dict)
def get_quotation_versions(quotation_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    quotation = db.query(Quotation).filter(Quotation.id == quotation_id).first()
    if not quotation:
        raise HTTPException(status_code=404, detail="报价单不存在")
    versions = []
    current_data = quotation.to_dict()
    versions.append({
        "version": 1,
        "action": "创建",
        "time": quotation.create_time.isoformat() if quotation.create_time else None,
        "user": getattr(quotation, 'owner_id', None),
        "summary": f"初始版本，金额: ¥{current_data.get('total_amount', 0)}"
    })
    if quotation.update_time and quotation.update_time != quotation.create_time:
        versions.append({
            "version": len(versions) + 1,
            "action": "修改",
            "time": quotation.update_time.isoformat(),
            "user": getattr(quotation, 'owner_id', None),
            "summary": f"编辑修改，最终金额: ¥{current_data.get('final_amount', 0)}"
        })
    if quotation.status == 2:
        versions.append({
            "version": len(versions) + 1,
            "action": "接受",
            "time": quotation.update_time.isoformat() if quotation.update_time else None,
            "summary": "客户接受报价单"
        })
    return {"code": 200, "message": "success", "data": versions}
