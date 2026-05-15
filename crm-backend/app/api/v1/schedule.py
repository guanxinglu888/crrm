"""
统一日程管理API
将所有带日期的业务数据整合到日程管理中

整合范围：
1. 日程提醒（reminder）- 原生日程
2. 客户回访（follow_up）- 回访计划
3. 交付阶段（delivery_phase）- 交付里程碑
4. 合同回款（payment_plan）- 付款计划
5. 合同到期（contract）- 合同结束日期
6. 商机跟进（opportunity）- 预计成交日期
"""

from datetime import datetime, timedelta, date
from typing import Optional, List
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import Reminder, FollowUp, Contract, Opportunity, Delivery
from app.models.enhanced_models import ContractPaymentPlan, DeliveryPhase
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/schedule", tags=["统一日程管理"])


class UnifiedScheduleItem:
    """统一日程项"""
    def __init__(
        self,
        id: int,
        source_type: str,
        source_id: int,
        title: str,
        description: str,
        schedule_date: datetime,
        end_date: Optional[datetime],
        priority: str,
        status: int,
        status_text: str,
        related_customer: str,
        related_contract: str,
        owner_name: str,
        url: str,
        color: str
    ):
        self.id = id
        self.source_type = source_type
        self.source_id = source_id
        self.title = title
        self.description = description
        self.schedule_date = schedule_date
        self.end_date = end_date
        self.priority = priority
        self.status = status
        self.status_text = status_text
        self.related_customer = related_customer
        self.related_contract = related_contract
        self.owner_name = owner_name
        self.url = url
        self.color = color

    def to_dict(self):
        return {
            "id": self.id,
            "source_type": self.source_type,
            "source_id": self.source_id,
            "title": self.title,
            "description": self.description,
            "schedule_date": self.schedule_date.strftime("%Y-%m-%d %H:%M") if self.schedule_date else "",
            "end_date": self.end_date.strftime("%Y-%m-%d %H:%M") if self.end_date else "",
            "priority": self.priority,
            "status": self.status,
            "status_text": self.status_text,
            "related_customer": self.related_customer,
            "related_contract": self.related_contract,
            "owner_name": self.owner_name,
            "url": self.url,
            "color": self.color
        }


SOURCE_TYPE_CONFIG = {
    "reminder": {"name": "日程", "color": "#409EFF", "icon": "🔔"},
    "follow_up": {"name": "回访", "color": "#67C23A", "icon": "📞"},
    "delivery": {"name": "交付", "color": "#E6A23C", "icon": "📦"},
    "payment": {"name": "回款", "color": "#F56C6C", "icon": "💰"},
    "contract_expiry": {"name": "合同到期", "color": "#909399", "icon": "📄"},
    "opportunity": {"name": "商机", "color": "#9C27B0", "icon": "💎"},
}


def get_status_text(source_type: str, status: int) -> str:
    """获取状态文本"""
    status_maps = {
        "reminder": {0: "待提醒", 1: "已提醒", 2: "已完成", 3: "已忽略"},
        "follow_up": {0: "待回访", 1: "已回访", 2: "已取消"},
        "delivery": {0: "未开始", 1: "进行中", 2: "已完成"},
        "payment": {0: "待付款", 1: "已付款", 2: "已逾期"},
        "contract_expiry": {0: "执行中", 1: "即将到期", 2: "已到期"},
        "opportunity": {0: "跟进中", 1: "已成交", 2: "已失败", 3: "已搁置"},
    }
    return status_maps.get(source_type, {}).get(status, "未知")


@router.get("/list", summary="获取统一日程列表")
async def get_schedule_list(
    start_date: Optional[str] = Query(None, description="开始日期 YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="结束日期 YYYY-MM-DD"),
    source_types: Optional[str] = Query(None, description="日程类型，多个用逗号分隔 reminder,follow_up,delivery,payment,contract_expiry,opportunity"),
    status: Optional[int] = Query(None, description="状态筛选"),
    keyword: Optional[str] = Query(None, description="关键词搜索"),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取统一日程列表，整合所有带日期的业务数据"""
    user_id = current_user["id"]
    is_admin = current_user["role"] in ["admin", "sales_manager"]

    items = []
    type_list = source_types.split(",") if source_types else list(SOURCE_TYPE_CONFIG.keys())

    today = date.today()
    default_start = (today - timedelta(days=7)).strftime("%Y-%m-%d")
    default_end = (today + timedelta(days=30)).strftime("%Y-%m-%d")

    start_dt = datetime.strptime(start_date or default_start, "%Y-%m-%d")
    end_dt = datetime.strptime(end_date or default_end, "%Y-%m-%d") + timedelta(days=1)

    if "reminder" in type_list:
        query = db.query(Reminder).filter(
            Reminder.reminder_time >= start_dt,
            Reminder.reminder_time < end_dt
        )
        if not is_admin:
            query = query.filter(Reminder.owner_id == user_id)
        if status is not None:
            query = query.filter(Reminder.status == status)

        for r in query.all():
            config = SOURCE_TYPE_CONFIG["reminder"]
            customer_name = ""
            contract_name = ""

            if r.related_type == "customer":
                from app.models import Customer
                customer = db.query(Customer).filter(Customer.id == r.related_id).first()
                if customer:
                    customer_name = customer.company_name
            elif r.related_type == "contract":
                contract = db.query(Contract).filter(Contract.id == r.related_id).first()
                if contract:
                    contract_name = contract.contract_name
                    if contract.customer_id:
                        customer = db.query(Customer).filter(Customer.id == contract.customer_id).first()
                        if customer:
                            customer_name = customer.company_name

            if keyword and keyword not in (r.title or "") and keyword not in (r.content or "") and keyword not in customer_name:
                continue

            items.append(UnifiedScheduleItem(
                id=r.id,
                source_type="reminder",
                source_id=r.id,
                title=r.title or "日程提醒",
                description=r.content or "",
                schedule_date=r.reminder_time,
                end_date=None,
                priority=r.priority or "medium",
                status=r.status,
                status_text=get_status_text("reminder", r.status),
                related_customer=customer_name,
                related_contract=contract_name,
                owner_name="",
                url=f"/reminder",
                color=config["color"]
            ))

    if "follow_up" in type_list:
        query = db.query(FollowUp).filter(
            FollowUp.follow_time >= start_dt,
            FollowUp.follow_time < end_dt
        )
        if not is_admin:
            query = query.filter(FollowUp.follow_person == user_id)
        if status is not None:
            query = query.filter(FollowUp.status == status)

        for f in query.all():
            config = SOURCE_TYPE_CONFIG["follow_up"]
            customer_name = ""
            contract_name = ""

            if f.customer_id:
                customer = db.query(Customer).filter(Customer.id == f.customer_id).first()
                if customer:
                    customer_name = customer.company_name
            if f.contract_id:
                contract = db.query(Contract).filter(Contract.id == f.contract_id).first()
                if contract:
                    contract_name = contract.contract_name

            if keyword and keyword not in (f.content or "") and keyword not in customer_name:
                continue

            items.append(UnifiedScheduleItem(
                id=f.id,
                source_type="follow_up",
                source_id=f.id,
                title=f"回访：{f.follow_type or '客户回访'}",
                description=f.content or "",
                schedule_date=f.follow_time,
                end_date=None,
                priority="medium",
                status=f.status,
                status_text=get_status_text("follow_up", f.status),
                related_customer=customer_name,
                related_contract=contract_name,
                owner_name="",
                url=f"/follow-up",
                color=config["color"]
            ))

    if "delivery" in type_list:
        try:
            query = db.query(DeliveryPhase).filter(
                DeliveryPhase.plan_start_date.isnot(None),
                DeliveryPhase.plan_start_date >= start_dt.date(),
                DeliveryPhase.plan_start_date < end_dt.date()
            )
            if status is not None:
                query = query.filter(DeliveryPhase.status == status)

            for dp in query.all():
                config = SOURCE_TYPE_CONFIG["delivery"]
                customer_name = ""
                contract_name = ""

                delivery = db.query(Delivery).filter(Delivery.id == dp.delivery_id).first()
                if delivery:
                    contract = db.query(Contract).filter(Contract.id == delivery.contract_id).first()
                    if contract:
                        contract_name = contract.contract_name
                        if contract.customer_id:
                            customer = db.query(Customer).filter(Customer.id == contract.customer_id).first()
                            if customer:
                                customer_name = customer.company_name

                if keyword and keyword not in (dp.phase_name or "") and keyword not in contract_name:
                    continue

                items.append(UnifiedScheduleItem(
                    id=dp.id,
                    source_type="delivery",
                    source_id=dp.id,
                    title=f"交付阶段：{dp.phase_name}",
                    description=dp.description or "",
                    schedule_date=datetime.combine(dp.plan_start_date, datetime.min.time()),
                    end_date=datetime.combine(dp.plan_end_date, datetime.min.time()) if dp.plan_end_date else None,
                    priority="medium",
                    status=dp.status,
                    status_text=get_status_text("delivery", dp.status),
                    related_customer=customer_name,
                    related_contract=contract_name,
                    owner_name="",
                    url=f"/delivery",
                    color=config["color"]
                ))
        except Exception as e:
            logger.error(f"查询交付阶段数据失败: {str(e)}")

    if "payment" in type_list:
        try:
            query = db.query(ContractPaymentPlan).filter(
                ContractPaymentPlan.plan_date.isnot(None),
                ContractPaymentPlan.plan_date >= start_dt,
                ContractPaymentPlan.plan_date < end_dt
            )
            if status is not None:
                query = query.filter(ContractPaymentPlan.status == status)

            for pp in query.all():
                config = SOURCE_TYPE_CONFIG["payment"]
                customer_name = ""
                contract_name = ""

                contract = db.query(Contract).filter(Contract.id == pp.contract_id).first()
                if contract:
                    contract_name = contract.contract_name
                    if contract.customer_id:
                        customer = db.query(Customer).filter(Customer.id == contract.customer_id).first()
                        if customer:
                            customer_name = customer.company_name

                if keyword and keyword not in contract_name:
                    continue

                items.append(UnifiedScheduleItem(
                    id=pp.id,
                    source_type="payment",
                    source_id=pp.id,
                    title=f"回款：第{pp.installment_no}期 ¥{float(pp.plan_amount or 0):,.0f}",
                    description=f"付款条件：{pp.payment_condition or ''}",
                    schedule_date=pp.plan_date if isinstance(pp.plan_date, datetime) else datetime.combine(pp.plan_date, datetime.min.time()),
                    end_date=None,
                    priority="high" if pp.status == 2 else "medium",
                    status=pp.status,
                    status_text=get_status_text("payment", pp.status),
                    related_customer=customer_name,
                    related_contract=contract_name,
                    owner_name="",
                    url=f"/contract",
                    color=config["color"]
                ))
        except Exception as e:
            logger.error(f"查询付款计划数据失败: {str(e)}")

    if "contract_expiry" in type_list:
        query = db.query(Contract).filter(
            Contract.end_date >= start_dt.date(),
            Contract.end_date < end_dt.date(),
            Contract.status.in_([0, 1])
        )
        if status is not None:
            query = query.filter(Contract.status == status)

        for c in query.all():
            config = SOURCE_TYPE_CONFIG["contract_expiry"]
            customer_name = ""

            if c.customer_id:
                customer = db.query(Customer).filter(Customer.id == c.customer_id).first()
                if customer:
                    customer_name = customer.company_name

            days_until = (c.end_date - today).days
            if days_until < 0:
                contract_status = 2
            elif days_until <= 30:
                contract_status = 1
            else:
                contract_status = 0

            if status is not None and status != contract_status:
                continue

            if keyword and keyword not in (c.contract_name or "") and keyword not in customer_name:
                continue

            items.append(UnifiedScheduleItem(
                id=c.id,
                source_type="contract_expiry",
                source_id=c.id,
                title=f"合同到期：{c.contract_name}",
                description=f"距到期还有{days_until}天" if days_until >= 0 else f"已到期{-days_until}天",
                schedule_date=datetime.combine(c.end_date, datetime.min.time()),
                end_date=None,
                priority="critical" if days_until <= 7 else ("high" if days_until <= 30 else "medium"),
                status=contract_status,
                status_text=get_status_text("contract_expiry", contract_status),
                related_customer=customer_name,
                related_contract=c.contract_name,
                owner_name="",
                url=f"/contract",
                color=config["color"]
            ))

    if "opportunity" in type_list:
        from app.models import Customer
        query = db.query(Opportunity).filter(Opportunity.expected_close_date.isnot(None))
        query = query.filter(
            Opportunity.expected_close_date >= start_dt.date(),
            Opportunity.expected_close_date < end_dt.date()
        )
        if not is_admin:
            query = query.filter(Opportunity.owner_id == user_id)
        if status is not None:
            query = query.filter(Opportunity.status == status)

        for o in query.all():
            config = SOURCE_TYPE_CONFIG["opportunity"]
            customer_name = ""

            if o.customer_id:
                customer = db.query(Customer).filter(Customer.id == o.customer_id).first()
                if customer:
                    customer_name = customer.company_name

            if keyword and keyword not in (o.name or "") and keyword not in customer_name:
                continue

            items.append(UnifiedScheduleItem(
                id=o.id,
                source_type="opportunity",
                source_id=o.id,
                title=f"商机成交：{o.name}",
                description=f"预计金额：¥{float(o.amount or 0):,.0f}",
                schedule_date=datetime.combine(o.expected_close_date, datetime.min.time()),
                end_date=None,
                priority="medium",
                status=o.status,
                status_text=get_status_text("opportunity", o.status),
                related_customer=customer_name,
                related_contract="",
                owner_name="",
                url=f"/opportunity",
                color=config["color"]
            ))

    items.sort(key=lambda x: x.schedule_date or datetime.max)

    total = len(items)
    start = (page - 1) * size
    end = start + size
    paged_items = items[start:end]

    return {
        "code": 200,
        "message": "success",
        "data": {
            "items": [item.to_dict() for item in paged_items],
            "total": total,
            "page": page,
            "size": size
        }
    }


@router.get("/calendar", summary="获取日历视图数据")
async def get_calendar_data(
    year: int = Query(None, description="年份"),
    month: int = Query(None, description="月份 1-12"),
    start_date: Optional[str] = Query(None, description="开始日期 YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="结束日期 YYYY-MM-DD"),
    source_types: Optional[str] = Query(None, description="日程类型"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取日历视图数据，按日期分组"""
    user_id = current_user["id"]
    is_admin = current_user["role"] in ["admin", "sales_manager"]

    if year and month:
        start_dt = datetime(year, month, 1)
        if month == 12:
            end_dt = datetime(year + 1, 1, 1)
        else:
            end_dt = datetime(year, month + 1, 1)
    elif start_date and end_date:
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)
    else:
        today = date.today()
        start_dt = datetime(today.year, today.month, 1)
        if today.month == 12:
            end_dt = datetime(today.year + 1, 1, 1)
        else:
            end_dt = datetime(today.year, today.month + 1, 1)

    type_list = source_types.split(",") if source_types else list(SOURCE_TYPE_CONFIG.keys())

    calendar_data = {}

    if "reminder" in type_list:
        query = db.query(Reminder).filter(
            Reminder.reminder_time >= start_dt,
            Reminder.reminder_time < end_dt
        )
        if not is_admin:
            query = query.filter(Reminder.owner_id == user_id)

        for r in query.all():
            day_key = r.reminder_time.strftime("%Y-%m-%d")
            if day_key not in calendar_data:
                calendar_data[day_key] = {"date": day_key, "items": [], "count": 0}

            calendar_data[day_key]["items"].append({
                "id": r.id,
                "source_type": "reminder",
                "title": r.title or "日程提醒",
                "time": r.reminder_time.strftime("%H:%M"),
                "priority": r.priority or "medium",
                "status": r.status,
                "status_text": get_status_text("reminder", r.status)
            })
            calendar_data[day_key]["count"] += 1

    if "follow_up" in type_list:
        query = db.query(FollowUp).filter(
            FollowUp.follow_time >= start_dt,
            FollowUp.follow_time < end_dt
        )
        if not is_admin:
            query = query.filter(FollowUp.follow_person == user_id)

        for f in query.all():
            day_key = f.follow_time.strftime("%Y-%m-%d")
            if day_key not in calendar_data:
                calendar_data[day_key] = {"date": day_key, "items": [], "count": 0}

            calendar_data[day_key]["items"].append({
                "id": f.id,
                "source_type": "follow_up",
                "title": f"回访：{f.follow_type or '客户回访'}",
                "time": f.follow_time.strftime("%H:%M"),
                "priority": "medium",
                "status": f.status,
                "status_text": get_status_text("follow_up", f.status)
            })
            calendar_data[day_key]["count"] += 1

    if "payment" in type_list:
        try:
            query = db.query(ContractPaymentPlan).filter(
                ContractPaymentPlan.plan_date.isnot(None),
                ContractPaymentPlan.plan_date >= start_dt,
                ContractPaymentPlan.plan_date < end_dt
            )

            for pp in query.all():
                plan_dt = pp.plan_date if isinstance(pp.plan_date, datetime) else pp.plan_date
                if hasattr(plan_dt, 'strftime'):
                    day_key = plan_dt.strftime("%Y-%m-%d")
                elif hasattr(plan_dt, 'isoformat'):
                    day_key = plan_dt.isoformat()[:10]
                else:
                    continue
                if day_key not in calendar_data:
                    calendar_data[day_key] = {"date": day_key, "items": [], "count": 0}

                calendar_data[day_key]["items"].append({
                    "id": pp.id,
                    "source_type": "payment",
                    "title": f"回款：第{pp.installment_no}期 ¥{float(pp.plan_amount or 0):,.0f}",
                    "time": "00:00",
                    "priority": "high" if pp.status == 2 else "medium",
                    "status": pp.status,
                    "status_text": get_status_text("payment", pp.status)
                })
                calendar_data[day_key]["count"] += 1
        except Exception as e:
            logger.error(f"日历视图查询付款计划失败: {str(e)}")

    if "contract_expiry" in type_list:
        query = db.query(Contract).filter(
            Contract.end_date >= start_dt.date(),
            Contract.end_date < end_dt.date()
        )

        for c in query.all():
            day_key = c.end_date.strftime("%Y-%m-%d")
            if day_key not in calendar_data:
                calendar_data[day_key] = {"date": day_key, "items": [], "count": 0}

            calendar_data[day_key]["items"].append({
                "id": c.id,
                "source_type": "contract_expiry",
                "title": f"合同到期：{c.contract_name}",
                "time": "00:00",
                "priority": "critical",
                "status": c.status,
                "status_text": get_status_text("contract_expiry", c.status)
            })
            calendar_data[day_key]["count"] += 1

    if "delivery" in type_list:
        try:
            query = db.query(DeliveryPhase).filter(
                DeliveryPhase.plan_start_date.isnot(None),
                DeliveryPhase.plan_start_date >= start_dt.date(),
                DeliveryPhase.plan_start_date < end_dt.date()
            )

            for dp in query.all():
                if not dp.plan_start_date:
                    continue
                day_key = dp.plan_start_date.strftime("%Y-%m-%d")
                if day_key not in calendar_data:
                    calendar_data[day_key] = {"date": day_key, "items": [], "count": 0}

                calendar_data[day_key]["items"].append({
                    "id": dp.id,
                    "source_type": "delivery",
                    "title": f"交付：{dp.phase_name}",
                    "time": "00:00",
                    "priority": "medium",
                    "status": dp.status,
                    "status_text": get_status_text("delivery", dp.status)
                })
                calendar_data[day_key]["count"] += 1
        except Exception as e:
            logger.error(f"日历视图查询交付阶段失败: {str(e)}")

    if "opportunity" in type_list:
        query = db.query(Opportunity).filter(Opportunity.expected_close_date.isnot(None))
        query = query.filter(
            Opportunity.expected_close_date >= start_dt.date(),
            Opportunity.expected_close_date < end_dt.date()
        )

        for o in query.all():
            day_key = o.expected_close_date.strftime("%Y-%m-%d")
            if day_key not in calendar_data:
                calendar_data[day_key] = {"date": day_key, "items": [], "count": 0}

            calendar_data[day_key]["items"].append({
                "id": o.id,
                "source_type": "opportunity",
                "title": f"商机成交：{o.name}",
                "time": "00:00",
                "priority": "medium",
                "status": o.status,
                "status_text": get_status_text("opportunity", o.status)
            })
            calendar_data[day_key]["count"] += 1

    sorted_dates = sorted(calendar_data.keys())
    result = [calendar_data[d] for d in sorted_dates]

    return {
        "code": 200,
        "message": "success",
        "data": {
            "dates": result,
            "start_date": start_dt.strftime("%Y-%m-%d"),
            "end_date": (end_dt - timedelta(days=1)).strftime("%Y-%m-%d"),
            "total_count": sum(d["count"] for d in result)
        }
    }


@router.get("/today", summary="获取今日日程")
async def get_today_schedule(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取今日所有日程"""
    user_id = current_user["id"]
    is_admin = current_user["role"] in ["admin", "sales_manager"]

    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1)

    items = []

    query = db.query(Reminder).filter(
        Reminder.reminder_time >= today_start,
        Reminder.reminder_time < today_end
    )
    if not is_admin:
        query = query.filter(Reminder.owner_id == user_id)

    for r in query.all():
        items.append({
            "id": r.id,
            "source_type": "reminder",
            "title": r.title or "日程提醒",
            "content": r.content,
            "time": r.reminder_time.strftime("%H:%M"),
            "priority": r.priority or "medium",
            "status": r.status,
            "url": "/reminder"
        })

    query = db.query(FollowUp).filter(
        FollowUp.follow_time >= today_start,
        FollowUp.follow_time < today_end
    )
    if not is_admin:
        query = query.filter(FollowUp.follow_person == user_id)

    for f in query.all():
        items.append({
            "id": f.id,
            "source_type": "follow_up",
            "title": f"回访：{f.follow_type or '客户回访'}",
            "content": f.content,
            "time": f.follow_time.strftime("%H:%M"),
            "priority": "medium",
            "status": f.status,
            "url": "/follow-up"
        })

    today_date = date.today()
    try:
        for pp in db.query(ContractPaymentPlan).filter(
            ContractPaymentPlan.plan_date.isnot(None),
            func.date(ContractPaymentPlan.plan_date) == today_date
        ).all():
            items.append({
                "id": pp.id,
                "source_type": "payment",
                "title": f"回款：第{pp.installment_no}期 ¥{float(pp.plan_amount or 0):,.0f}",
                "content": f"付款条件：{pp.payment_condition or ''}",
                "time": "00:00",
                "priority": "high" if pp.status == 2 else "medium",
                "status": pp.status,
                "url": "/contract"
            })
    except Exception as e:
        logger.error(f"今日日程查询付款计划失败: {str(e)}")

    for c in db.query(Contract).filter(Contract.end_date == today_date).all():
        items.append({
            "id": c.id,
            "source_type": "contract_expiry",
            "title": f"合同到期：{c.contract_name}",
            "content": f"合同结束日期",
            "time": "00:00",
            "priority": "critical",
            "status": c.status,
            "url": "/contract"
        })

    items.sort(key=lambda x: x["time"])

    return {
        "code": 200,
        "message": "success",
        "data": {
            "items": items,
            "total": len(items),
            "date": today_date.strftime("%Y-%m-%d")
        }
    }


@router.get("/stats", summary="获取日程统计")
async def get_schedule_stats(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取日程统计信息"""
    user_id = current_user["id"]
    is_admin = current_user["role"] in ["admin", "sales_manager"]

    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=7)
    month_start = today.replace(day=1)
    if month_start.month == 12:
        month_end = month_start.replace(year=month_start.year + 1, month=1)
    else:
        month_end = month_start.replace(month=month_start.month + 1)

    stats = {
        "today": {"total": 0, "by_type": {}},
        "this_week": {"total": 0, "by_type": {}},
        "this_month": {"total": 0, "by_type": {}}
    }

    reminder_query_base = db.query(Reminder)
    if not is_admin:
        reminder_query_base = reminder_query_base.filter(Reminder.owner_id == user_id)

    today_start = datetime.combine(today, datetime.min.time())
    today_end = today_start + timedelta(days=1)
    week_start_dt = datetime.combine(week_start, datetime.min.time())
    week_end_dt = datetime.combine(week_end, datetime.min.time())
    month_start_dt = datetime.combine(month_start, datetime.min.time())
    month_end_dt = datetime.combine(month_end, datetime.min.time())

    today_reminders = reminder_query_base.filter(
        Reminder.reminder_time >= today_start,
        Reminder.reminder_time < today_end
    ).count()
    week_reminders = reminder_query_base.filter(
        Reminder.reminder_time >= week_start_dt,
        Reminder.reminder_time < week_end_dt
    ).count()
    month_reminders = reminder_query_base.filter(
        Reminder.reminder_time >= month_start_dt,
        Reminder.reminder_time < month_end_dt
    ).count()

    stats["today"]["total"] += today_reminders
    stats["today"]["by_type"]["reminder"] = today_reminders
    stats["this_week"]["total"] += week_reminders
    stats["this_week"]["by_type"]["reminder"] = week_reminders
    stats["this_month"]["total"] += month_reminders
    stats["this_month"]["by_type"]["reminder"] = month_reminders

    followup_query_base = db.query(FollowUp)
    if not is_admin:
        followup_query_base = followup_query_base.filter(FollowUp.follow_person == user_id)

    today_followups = followup_query_base.filter(
        FollowUp.follow_time >= today_start,
        FollowUp.follow_time < today_end
    ).count()
    week_followups = followup_query_base.filter(
        FollowUp.follow_time >= week_start_dt,
        FollowUp.follow_time < week_end_dt
    ).count()
    month_followups = followup_query_base.filter(
        FollowUp.follow_time >= month_start_dt,
        FollowUp.follow_time < month_end_dt
    ).count()

    stats["today"]["total"] += today_followups
    stats["today"]["by_type"]["follow_up"] = today_followups
    stats["this_week"]["total"] += week_followups
    stats["this_week"]["by_type"]["follow_up"] = week_followups
    stats["this_month"]["total"] += month_followups
    stats["this_month"]["by_type"]["follow_up"] = month_followups

    try:
        today_payments = db.query(ContractPaymentPlan).filter(
            ContractPaymentPlan.plan_date.isnot(None),
            func.date(ContractPaymentPlan.plan_date) == today
        ).count()
        week_payments = db.query(ContractPaymentPlan).filter(
            ContractPaymentPlan.plan_date.isnot(None),
            func.date(ContractPaymentPlan.plan_date) >= week_start,
            func.date(ContractPaymentPlan.plan_date) < week_end
        ).count()
        month_payments = db.query(ContractPaymentPlan).filter(
            ContractPaymentPlan.plan_date.isnot(None),
            func.date(ContractPaymentPlan.plan_date) >= month_start,
            func.date(ContractPaymentPlan.plan_date) < month_end
        ).count()

        stats["today"]["total"] += today_payments
        stats["today"]["by_type"]["payment"] = today_payments
        stats["this_week"]["total"] += week_payments
        stats["this_week"]["by_type"]["payment"] = week_payments
        stats["this_month"]["total"] += month_payments
        stats["this_month"]["by_type"]["payment"] = month_payments
    except Exception as e:
        logger.error(f"统计查询付款计划失败: {str(e)}")
        stats["today"]["by_type"]["payment"] = 0
        stats["this_week"]["by_type"]["payment"] = 0
        stats["this_month"]["by_type"]["payment"] = 0

    today_expiry = db.query(Contract).filter(Contract.end_date == today).count()
    week_expiry = db.query(Contract).filter(
        Contract.end_date >= week_start,
        Contract.end_date < week_end
    ).count()
    month_expiry = db.query(Contract).filter(
        Contract.end_date >= month_start,
        Contract.end_date < month_end
    ).count()

    stats["today"]["total"] += today_expiry
    stats["today"]["by_type"]["contract_expiry"] = today_expiry
    stats["this_week"]["total"] += week_expiry
    stats["this_week"]["by_type"]["contract_expiry"] = week_expiry
    stats["this_month"]["total"] += month_expiry
    stats["this_month"]["by_type"]["contract_expiry"] = month_expiry

    return {
        "code": 200,
        "message": "success",
        "data": stats
    }


@router.put("/reminder/{id}/status", summary="更新日程状态")
async def update_schedule_status(
    id: int,
    source_type: str = Query(..., description="日程类型"),
    status: int = Query(..., description="新状态"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """更新日程状态"""
    user_id = current_user["id"]
    is_admin = current_user["role"] in ["admin", "sales_manager"]

    try:
        if source_type == "reminder":
            reminder = db.query(Reminder).filter(Reminder.id == id).first()
            if not reminder:
                raise HTTPException(status_code=404, detail="日程不存在")
            if not is_admin and reminder.owner_id != user_id:
                raise HTTPException(status_code=403, detail="无权限操作")
            reminder.status = status
            db.commit()
            return {"code": 200, "message": "状态更新成功"}

        elif source_type == "follow_up":
            followup = db.query(FollowUp).filter(FollowUp.id == id).first()
            if not followup:
                raise HTTPException(status_code=404, detail="回访记录不存在")
            if not is_admin and followup.follow_person != user_id:
                raise HTTPException(status_code=403, detail="无权限操作")
            followup.status = status
            db.commit()
            return {"code": 200, "message": "状态更新成功"}

        elif source_type == "delivery":
            phase = db.query(DeliveryPhase).filter(DeliveryPhase.id == id).first()
            if not phase:
                raise HTTPException(status_code=404, detail="交付阶段不存在")
            phase.status = status
            db.commit()
            return {"code": 200, "message": "状态更新成功"}

        elif source_type == "payment":
            payment = db.query(ContractPaymentPlan).filter(ContractPaymentPlan.id == id).first()
            if not payment:
                raise HTTPException(status_code=404, detail="付款计划不存在")
            payment.status = status
            db.commit()
            return {"code": 200, "message": "状态更新成功"}

        else:
            raise HTTPException(status_code=400, detail="不支持的日程类型")

    except HTTPException:
        raise
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="状态更新失败，请稍后重试或联系管理员")
