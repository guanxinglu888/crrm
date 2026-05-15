from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import Performance, CostProfit, Reminder, User
from app.schemas import CostProfitCreate, CostProfitUpdate, PerformanceCreate, PerformanceUpdate, ReminderCreate, ReminderUpdate

router = APIRouter(prefix="/api/performance", tags=["业绩统计"])
performance_router = router
cost_profit_router = APIRouter(prefix="/api/cost-profit", tags=["成本利润"])
reminder_router = APIRouter(prefix="/api/reminder", tags=["日程提醒"])


@performance_router.get("/", response_model=dict)
def get_performance_root(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """业绩统计根路径"""
    return {"code": 200, "message": "success", "data": {"module": "performance", "version": "1.0"}}


@performance_router.get("/list", response_model=dict)
def get_performance_list(
    page: int = 1, size: int = 20, month: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    query = db.query(Performance)
    if month:
        year, mon = month.split('-')
        query = query.filter(Performance.year == int(year), Performance.month == int(mon))
    if current_user["role"] == "sales":
        query = query.filter(Performance.owner_id == current_user["id"])

    total = query.count()
    items = query.order_by(Performance.year.desc(), Performance.month.desc()).offset((page - 1) * size).limit(size).all()
    return {"code": 200, "message": "success", "data": {"total": total, "page": page, "size": size, "items": [item.to_dict() for item in items]}}


@performance_router.get("/stats", response_model=dict)
def get_performance_stats(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    query = db.query(Performance)
    if current_user["role"] == "sales":
        query = query.filter(Performance.owner_id == current_user["id"])
    total = query.count()
    total_target = sum(p.target_amount or 0 for p in query.all())
    by_year = {}
    for p in query.all():
        year_key = str(p.year)
        if year_key not in by_year:
            by_year[year_key] = {"count": 0, "total_target": 0}
        by_year[year_key]["count"] += 1
        by_year[year_key]["total_target"] += p.target_amount or 0
    return {
        "code": 200,
        "message": "success",
        "data": {
            "total": total,
            "total_target": total_target,
            "by_year": by_year
        }
    }


@performance_router.get("/ranking", response_model=dict)
def get_sales_ranking(
    year: Optional[int] = None,
    month: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取业绩排行"""
    from sqlalchemy import func

    # 默认查询当前年月
    now = datetime.now()
    if year is None:
        year = now.year
    if month is None:
        month = now.month

    # 查询所有销售的业绩
    query = db.query(
        Performance.owner_id,
        func.sum(Performance.contract_amount).label("total_actual"),
        func.sum(Performance.target_amount).label("total_target")
    ).filter(
        Performance.year == year,
        Performance.month == month
    ).group_by(Performance.owner_id)

    results = query.all()

    ranking = []
    for idx, (owner_id, total_actual, total_target) in enumerate(results, 1):
        user = db.query(User).filter(User.id == owner_id).first()
        completion_rate = round((total_actual or 0) / (total_target or 1) * 100, 1) if total_target else 0

        ranking.append({
            "rank": idx,
            "owner_id": owner_id,
            "owner_name": user.real_name or user.username if user else "未知",
            "total_actual": float(total_actual or 0),
            "total_target": float(total_target or 0),
            "completion_rate": completion_rate
        })

    # 按实际业绩排序
    ranking.sort(key=lambda x: x["total_actual"], reverse=True)
    # 重新设置排名
    for idx, item in enumerate(ranking, 1):
        item["rank"] = idx

    return {
        "code": 200,
        "message": "success",
        "data": {
            "year": year,
            "month": month,
            "ranking": ranking
        }
    }


@performance_router.post("/", response_model=dict)
def create_performance(performance: PerformanceCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    existing = db.query(Performance).filter(
        Performance.owner_id == performance.owner_id,
        Performance.year == performance.year,
        Performance.month == performance.month
    ).first()
    if existing:
        existing.target_amount = performance.target_amount
        db.commit()
        db.refresh(existing)
        return {"code": 200, "message": "业绩目标已更新", "data": existing.to_dict()}

    new_performance = Performance(**performance.model_dump())
    db.add(new_performance)
    db.commit()
    db.refresh(new_performance)
    return {"code": 200, "message": "业绩目标创建成功", "data": new_performance.to_dict()}


@performance_router.put("/{performance_id}", response_model=dict)
def update_performance(performance_id: int, performance: PerformanceUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_performance = db.query(Performance).filter(Performance.id == performance_id).first()
    if not db_performance:
        raise HTTPException(status_code=404, detail="业绩记录不存在")
    update_data = performance.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_performance, field, value)
    db.commit()
    db.refresh(db_performance)
    return {"code": 200, "message": "更新成功", "data": db_performance.to_dict()}


@cost_profit_router.get("/list", response_model=dict)
def get_cost_profit_list(
    page: int = 1, size: int = 20, keyword: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    query = db.query(CostProfit)
    if keyword:
        escaped = keyword.replace('%', '\\%').replace('_', '\\_')
        query = query.filter(CostProfit.project_name.like(f"%{escaped}%", escape='\\'))
    if current_user["role"] == "sales":
        query = query.filter(CostProfit.owner_id == current_user["id"])

    total = query.count()
    items = query.order_by(CostProfit.create_time.desc()).offset((page - 1) * size).limit(size).all()
    return {"code": 200, "message": "success", "data": {"total": total, "page": page, "size": size, "items": [item.to_dict() for item in items]}}


@cost_profit_router.post("/", response_model=dict)
def create_cost_profit(cost_profit: CostProfitCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    data = cost_profit.model_dump(exclude_none=True)
    new_cost_profit = CostProfit(**data, owner_id=current_user["id"])
    db.add(new_cost_profit)
    db.commit()
    db.refresh(new_cost_profit)
    return {"code": 200, "message": "创建成功", "data": new_cost_profit.to_dict()}


@cost_profit_router.put("/{cost_profit_id}", response_model=dict)
def update_cost_profit(cost_profit_id: int, cost_profit: CostProfitUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_cost_profit = db.query(CostProfit).filter(CostProfit.id == cost_profit_id).first()
    if not db_cost_profit:
        raise HTTPException(status_code=404, detail="记录不存在")
    allowed_fields = {'contract_id', 'customer_id', 'project_name', 'revenue', 'product_cost', 'labor_cost', 'other_cost', 'total_cost', 'profit', 'profit_rate', 'remark'}
    data = cost_profit.model_dump(exclude_none=True)
    for field, value in data.items():
        if field in allowed_fields:
            setattr(db_cost_profit, field, value)
    db.commit()
    db.refresh(db_cost_profit)
    return {"code": 200, "message": "更新成功", "data": db_cost_profit.to_dict()}


@cost_profit_router.delete("/{cost_profit_id}", response_model=dict)
def delete_cost_profit(cost_profit_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_cost_profit = db.query(CostProfit).filter(CostProfit.id == cost_profit_id).first()
    if not db_cost_profit:
        raise HTTPException(status_code=404, detail="记录不存在")
    db.delete(db_cost_profit)
    db.commit()
    return {"code": 200, "message": "删除成功"}


@reminder_router.get("/list", response_model=dict)
def get_reminder_list(
    page: int = 1, size: int = 20, reminder_type: Optional[str] = None, status: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    query = db.query(Reminder)
    if reminder_type:
        query = query.filter(Reminder.reminder_type == reminder_type)
    if status is not None:
        query = query.filter(Reminder.status == status)
    if current_user["role"] == "sales":
        query = query.filter(Reminder.owner_id == current_user["id"])

    total = query.count()
    items = query.order_by(Reminder.reminder_time.desc()).offset((page - 1) * size).limit(size).all()
    return {"code": 200, "message": "success", "data": {"total": total, "page": page, "size": size, "items": [item.to_dict() for item in items]}}


@reminder_router.post("/", response_model=dict)
def create_reminder(reminder: ReminderCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    new_reminder = Reminder(**reminder.model_dump(), owner_id=current_user["id"], status=0)
    db.add(new_reminder)
    db.commit()
    db.refresh(new_reminder)
    return {"code": 200, "message": "创建成功", "data": new_reminder.to_dict()}


@reminder_router.put("/{reminder_id}", response_model=dict)
def update_reminder(reminder_id: int, reminder: ReminderUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_reminder = db.query(Reminder).filter(Reminder.id == reminder_id).first()
    if not db_reminder:
        raise HTTPException(status_code=404, detail="提醒不存在")
    update_data = reminder.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_reminder, field, value)
    db.commit()
    db.refresh(db_reminder)
    return {"code": 200, "message": "更新成功", "data": db_reminder.to_dict()}


@reminder_router.delete("/{reminder_id}", response_model=dict)
def delete_reminder(reminder_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    db_reminder = db.query(Reminder).filter(Reminder.id == reminder_id).first()
    if not db_reminder:
        raise HTTPException(status_code=404, detail="提醒不存在")
    db.delete(db_reminder)
    db.commit()
    return {"code": 200, "message": "删除成功"}
