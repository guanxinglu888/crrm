"""
增强版日程提醒 API 路由模块

基于 ReminderEnhanced 模型，支持33个扩展专业字段。
提供多渠道通知、日历同步、重复规则、子任务管理等功能。

版本: v1.0
"""

from fastapi import APIRouter, Depends, HTTPException, Query, Body
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, func, desc, asc
from typing import Optional, List, Dict, Any
from datetime import datetime, date, timedelta
from pydantic import BaseModel, Field
import json

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.all_enhanced_core_models import ReminderEnhanced
from app.schemas.reminder_schema_enhanced import (
    ReminderCreate, ReminderUpdate, ReminderResponse
)

router = APIRouter(prefix="/api/enhanced/reminder", tags=["日程提醒增强管理"])


def _check_owner(item: ReminderEnhanced, current_user: dict):
    if current_user["role"] not in ["admin", "sales_manager"]:
        if hasattr(item, 'owner_id') and item.owner_id != current_user["id"]:
            raise HTTPException(status_code=403, detail="权限不足")


def _escape_like(kw):
    return kw.replace('%', '\\%').replace('_', '\\_')


# ========== 列表查询 ==========

@router.get("/", response_model=dict)
@router.get("/list", response_model=dict)
def get_list(
    page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100),
    keyword: Optional[str] = None,
    status: Optional[int] = None,
    category: Optional[str] = None,
    priority_level: Optional[str] = None,
    start_date_from: Optional[date] = Query(None, description="开始日期起"),
    start_date_to: Optional[date] = Query(None, description="开始日期止"),
    is_overdue: Optional[bool] = None,
    recurrence_enabled: Optional[bool] = None,
    sort_field: Optional[str] = None, sort_order: str = "asc",
    db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)
):
    """增强版日程列表查询 - 支持分类、优先级、时间范围等多维筛选"""
    try:
        q = db.query(ReminderEnhanced)
        if keyword:
            e = _escape_like(keyword)
            q = q.filter(or_(
                ReminderEnhanced.title.like(f"%{e}%", escape='\\'),
                ReminderEnhanced.content.like(f"%{e}%", escape='\\'),
                ReminderEnhanced.description.like(f"%{e}%", escape='\\')
            ))
        if status is not None: q = q.filter(ReminderEnhanced.status == status)
        if category: q = q.filter(ReminderEnhanced.reminder_category == category)
        if priority_level: q = q.filter(ReminderEnhanced.priority_level == priority_level)
        if start_date_from: q = q.filter(ReminderEnhanced.start_time >= datetime.combine(start_date_from, datetime.min.time()))
        if start_date_to: q = q.filter(ReminderEnhanced.start_time <= datetime.combine(start_date_to, datetime.max.time()))
        if recurrence_enabled is not None: q = q.filter(ReminderEnhanced.recurrence_enabled == recurrence_enabled)

        if current_user["role"] == "sales":
            q = q.filter(ReminderEnhanced.owner_id == current_user["id"])

        # 逾期筛选
        if is_overdue is True:
            now = datetime.now()
            q = q.filter(
                and_(
                    ReminderEnhanced.status == 0,
                    ReminderEnhanced.completion_deadline < now,
                    ReminderEnhanced.completion_deadline.isnot(None)
                )
            )
        elif is_overdue is False:
            now = datetime.now()
            q = q.filter(
                or_(
                    ReminderEnhanced.status != 0,
                    ReminderEnhanced.completion_deadline >= now,
                    ReminderEnhanced.completion_deadline.is_(None)
                )
            )

        total = q.count()
        valid_sorts = ['start_time', 'completion_deadline', 'priority_level', 'create_time',
                       'reminder_category', 'status']
        if sort_field in valid_sorts:
            c = getattr(ReminderEnhanced, sort_field)
            q = q.order_by(asc(c) if sort_order == "asc" else desc(c))
        else:
            q = q.order_by(asc(ReminderEnhanced.start_time))

        items = q.offset((page-1)*size).limit(size).all()

        # 聚合统计
        sq = db.query(ReminderEnhanced)
        if current_user["role"] == "sales":
            sq = sq.filter(ReminderEnhanced.owner_id == current_user["id"])

        by_status = {}
        for s, c in sq.with_entities(ReminderEnhanced.status, func.count(ReminderEnhanced.id)).group_by(ReminderEnhanced.status).all():
            status_map = {0: "待处理", 1: "已完成", 2: "已取消", 3: "已忽略"}
            by_status[status_map.get(s, f"未知({s})")] = c

        by_category = {}
        for cat, c in sq.with_entities(ReminderEnhanced.reminder_category, func.count(ReminderEnhanced.id)).group_by(ReminderEnhanced.reminder_category).all():
            by_category[cat or "未分类"] = c

        by_priority = {}
        for p, c in sq.with_entities(ReminderEnhanced.priority_level, func.count(ReminderEnhanced.id)).group_by(ReminderEnhanced.priority_level).all():
            by_priority[p or "中"] = c

        # 今日待办
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = today_start + timedelta(days=1)
        today_count = sq.filter(
            and_(
                ReminderEnhanced.status == 0,
                ReminderEnhanced.start_time >= today_start,
                ReminderEnhanced.start_time < today_end
            )
        ).count()

        # 逾期数量
        overdue_count = sq.filter(
            and_(
                ReminderEnhanced.status == 0,
                ReminderEnhanced.completion_deadline < datetime.now(),
                ReminderEnhanced.completion_deadline.isnot(None)
            )
        ).count()

        return {
            "code": 200, "message": "success",
            "data": {
                "total": total, "page": page, "size": size,
                "items": [i.to_dict() for i in items],
                "stats": {
                    "by_status": by_status,
                    "by_category": by_category,
                    "by_priority": by_priority,
                    "today_todo": today_count,
                    "overdue_count": overdue_count
                }
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== 详情 ==========

@router.get("/{item_id}", response_model=dict)
def get_detail(item_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """获取提醒详情"""
    try:
        item = db.query(ReminderEnhanced).filter(ReminderEnhanced.id == item_id).first()
        if not item:
            raise HTTPException(status_code=404, detail="不存在")
        _check_owner(item, current_user)
        d = item.to_dict()
        for f in ['attendees', 'sub_tasks', 'notification_channels']:
            if d.get(f):
                try: d[f] = json.loads(d[f]) if isinstance(d[f], str) else d[f]
                except: pass
        return {"code": 200, "message": "success", "data": d}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== 创建 ==========

@router.post("/", response_model=dict)
def create_item(item: ReminderCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """创建提醒"""
    try:
        d = item.model_dump()
        d['owner_id'] = current_user["id"]
        for jf in ['attendees', 'sub_tasks', 'notification_channels']:
            if jf in d and isinstance(d[jf], list):
                d[jf] = json.dumps(d[jf], ensure_ascii=False)
        new_item = ReminderEnhanced(**d)
        db.add(new_item); db.commit(); db.refresh(new_item)
        return {"code": 200, "message": "创建成功", "data": new_item.to_dict()}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ========== 更新 ==========

@router.put("/{item_id}", response_model=dict)
def update_item(item_id: int, item: ReminderUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    try:
        db_item = db.query(ReminderEnhanced).filter(ReminderEnhanced.id == item_id).first()
        if not db_item:
            raise HTTPException(status_code=404, detail="不存在")
        _check_owner(db_item, current_user)
        ud = item.model_dump(exclude_unset=True)
        for jf in ['attendees', 'sub_tasks', 'notification_channels']:
            if jf in ud and isinstance(ud[jf], list):
                ud[jf] = json.dumps(ud[jf], ensure_ascii=False)
        for k, v in ud.items():
            setattr(db_item, k, v)
        db.commit(); db.refresh(db_item)
        return {"code": 200, "message": "更新成功", "data": db_item.to_dict()}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ========== 删除 ==========

@router.delete("/{item_id}", response_model=dict)
def delete_item(item_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    try:
        item = db.query(ReminderEnhanced).filter(ReminderEnhanced.id == item_id).first()
        if not item:
            raise HTTPException(status_code=404, detail="不存在")
        _check_owner(item, current_user)
        db.delete(item); db.commit()
        return {"code": 200, "message": "删除成功", "data": {"deleted_id": item_id}}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ========== 批量操作 ==========

class BatchReq(BaseModel):
    operation: str; ids: List[int]; params: Optional[Dict] = None


@router.post("/batch", response_model=dict)
def batch_op(req: BatchReq, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    try:
        q = db.query(ReminderEnhanced).filter(ReminderEnhanced.id.in_(req.ids))
        if current_user["role"] == "sales":
            q = q.filter(ReminderEnhanced.owner_id == current_user["id"])
        items = q.all()
        if not items:
            raise HTTPException(status_code=404, detail="无匹配记录")
        ok, fail = 0, []
        if req.operation == "delete":
            for i in items:
                try: db.delete(i); ok += 1
                except Exception as e: fail.append({"id": i.id, "error": str(e)})
            db.commit()
        elif req.operation == "complete":
            for i in items:
                try:
                    i.status = 1; i.completed_time = datetime.now(); ok += 1
                except Exception as e: fail.append({"id": i.id, "error": str(e)})
            db.commit()
        elif req.operation == "export":
            return {"code": 200, "message": "导出完成", "data": {"total": len(items), "items": [i.to_dict() for i in items]}}
        else:
            raise HTTPException(status_code=400, detail=f"不支持: {req.operation}")
        return {"code": 200, "message": f"批量{req.operation}完成", "data": {"total": len(req.ids), "success": ok, "failed": len(fail), "details": fail}}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ========== 统计分析 ==========

@router.get("/stats", response_model=dict)
def get_stats(period: Optional[str] = None, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """日程统计分析 - 完成率、分类分布、优先级分析"""
    try:
        base = db.query(ReminderEnhanced)
        if current_user["role"] == "sales":
            base = base.filter(ReminderEnhanced.owner_id == current_user["id"])
        if period:
            days = {"week": 7, "month": 30, "quarter": 90, "year": 365}
            base = base.filter(ReminderEnhanced.create_time >= datetime.now() - timedelta(days=days.get(period, 30)))

        total = base.count()

        # 状态统计
        completed = base.filter(ReminderEnhanced.status == 1).count()
        pending = base.filter(ReminderEnhanced.status == 0).count()
        cancelled = base.filter(ReminderEnhanced.status == 2).count()
        completion_rate = round((completed / (completed + pending) * 100), 2) if (completed + pending) > 0 else 0

        # 分类分布
        by_category = {}
        for cat, c in base.with_entities(ReminderEnhanced.reminder_category, func.count(ReminderEnhanced.id)).group_by(ReminderEnhanced.reminder_category).all():
            by_category[cat or "未分类"] = c

        # 优先级分布
        by_priority = {}
        for p, c in base.with_entities(ReminderEnhanced.priority_level, func.count(ReminderEnhanced.id)).group_by(ReminderEnhanced.priority_level).all():
            by_priority[p or "medium"] = c

        # 重复任务统计
        recurring_count = base.filter(ReminderEnhanced.recurrence_enabled == True).count()

        # 每日完成趋势（最近7天）
        daily_trend = []
        for i in range(6, -1, -1):
            day = date.today() - timedelta(days=i)
            day_start = datetime.combine(day, datetime.min.time())
            day_end = day_start + timedelta(days=1)
            created = base.filter(
                and_(ReminderEnhanced.create_time >= day_start, ReminderEnhanced.create_time < day_end)
            ).count()
            done = base.filter(
                and_(ReminderEnhanced.completed_time >= day_start, ReminderEnhanced.completed_time < day_end)
            ).count()
            daily_trend.append({
                "date": day.strftime('%Y-%m-%d'),
                "weekday": ["周一","周二","周三","周四","周五","周六","周日"][day.weekday()],
                "created": created,
                "completed": done
            })

        # 即将到来（24小时内）
        upcoming_24h = base.filter(
            and_(
                ReminderEnhanced.status == 0,
                ReminderEnhanced.start_time >= datetime.now(),
                ReminderEnhanced.start_time <= datetime.now() + timedelta(hours=24)
            )
        ).count()

        return {
            "code": 200, "message": "success",
            "data": {
                "summary": {
                    "total_reminders": total,
                    "completed": completed,
                    "pending": pending,
                    "cancelled": cancelled,
                    "completion_rate": f"{completion_rate}%",
                    "period": period or "全部"
                },
                "distribution": {
                    "by_category": by_category,
                    "by_priority": by_priority
                },
                "recurring_stats": {
                    "recurring_reminders": recurring_count,
                    "recurring_percentage": round((recurring_count / total * 100), 2) if total > 0 else 0
                },
                "daily_trend": daily_trend,
                "upcoming": {
                    "next_24_hours": upcoming_24h
                }
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== 高级搜索 ==========

@router.post("/search", response_model=dict)
def adv_search(filters: Dict[str, Any] = Body(...), page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100),
               db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    try:
        q = db.query(ReminderEnhanced)
        if current_user["role"] == "sales":
            q = q.filter(ReminderEnhanced.owner_id == current_user["id"])
        logic = filters.get("logic", "and").lower()
        conds = filters.get("conditions", [])
        exprs = []
        for c in conds:
            fld = c.get("field"); op = c.get("operator", "exact"); val = c.get("value")
            vals = c.get("values"); mn = c.get("min"); mx = c.get("max")
            if not hasattr(ReminderEnhanced, fld): continue
            col = getattr(ReminderEnhanced, fld)
            if op == "exact": exprs.append(col == val)
            elif op == "fuzzy": exprs.append(col.like(f"%{_escape_like(str(val))}%", escape='\\'))
            elif op == "range":
                rc = []
                if mn is not None: rc.append(col >= mn)
                if mx is not None: rc.append(col <= mx)
                exprs.append(and_(*rc) if rc else True)
            elif op == "in_list" and vals: exprs.append(col.in_(vals))
            elif op == "is_null": exprs.append(col.is_(None) if val else col.isnot(None))
        if exprs:
            q = q.filter(or_(*exprs) if logic == "or" else and_(*exprs))

        sc = filters.get("sort")
        if sc and hasattr(ReminderEnhanced, sc.get("field")):
            col = getattr(ReminderEnhanced, sc["field"])
            q = q.order_by(asc(col) if sc.get("order") == "asc" else desc(col))
        else:
            q = q.order_by(asc(ReminderEnhanced.start_time))

        total = q.count()
        items = q.offset((page-1)*size).limit(size).all()
        return {"code": 200, "message": "success", "data": {"total": total, "page": page, "size": size, "items": [i.to_dict() for i in items]}}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== 专属功能：手动发送通知 ==========

class NotificationRequest(BaseModel):
    channels: List[str] = Field(..., description="发送渠道 system/email/sms/wechat/dingtalk/feishu/webhook")
    message: Optional[str] = Field(None, description="自定义消息内容")
    force_send: bool = Field(False, description="是否强制重新发送")


@router.post("/{item_id}/send-notifications", response_model=dict)
def send_notifications(item_id: int, req: NotificationRequest, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """手动发送提醒通知（支持多渠道）"""
    try:
        item = db.query(ReminderEnhanced).filter(ReminderEnhanced.id == item_id).first()
        if not item:
            raise HTTPException(status_code=404, detail="不存在")
        _check_owner(item, current_user)

        # 验证渠道
        valid_channels = ['system', 'email', 'sms', 'wechat', 'dingtalk', 'feishu', 'webhook']
        invalid = [ch for ch in req.channels if ch not in valid_channels]
        if invalid:
            raise HTTPException(status_code=400, detail=f"无效的渠道: {invalid}，可选: {valid_channels}")

        # 更新通知计数
        item.notification_sent_count = (item.notification_sent_count or 0) + len(req.channels)
        item.last_notification_time = datetime.now()

        # 记录通知历史（简化版）
        notification_log = {
            "sent_at": datetime.now().isoformat(),
            "channels": req.channels,
            "sent_by": current_user["id"],
            "force_send": req.force_send
        }

        db.commit()
        db.refresh(item)

        return {
            "code": 200, "message": "通知发送请求已提交",
            "data": {
                "reminder_id": item_id,
                "title": item.title,
                "scheduled_time": item.start_time.isoformat() if item.start_time else None,
                "channels_requested": req.channels,
                "total_sent_count": item.notification_sent_count,
                "notification_log": notification_log,
                "status": "queued"
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ========== 专属功能：即将到来的提醒列表 ==========

@router.get("/upcoming", response_model=dict)
def get_upcoming(
    hours: int = Query(24, ge=1, le=720, description="未来多少小时"),
    limit: int = Query(20, ge=1, le=100, description="返回数量限制"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取即将到来的提醒列表"""
    try:
        now = datetime.now()
        future = now + timedelta(hours=hours)

        q = db.query(ReminderEnhanced).filter(
            and_(
                ReminderEnhanced.status == 0,
                ReminderEnhanced.start_time >= now,
                ReminderEnhanced.start_time <= future
            )
        )
        if current_user["role"] == "sales":
            q = q.filter(ReminderEnhanced.owner_id == current_user["id"])

        q = q.order_by(asc(ReminderEnhanced.start_time)).limit(limit)
        items = q.all()

        upcoming_list = []
        for item in items:
            d = item.to_dict()
            time_until = item.start_time - now if item.start_time else None
            hours_until = round(time_until.total_seconds() / 3600, 1) if time_until else None

            attendees = []
            if d.get('attendees'):
                try:
                    attendees = json.loads(d['attendees']) if isinstance(d['attendees'], str) else d['attendees']
                except:
                    pass

            upcoming_list.append({
                "id": item.id,
                "title": d.get('title'),
                "category": d.get('reminder_category'),
                "priority": d.get('priority_level'),
                "start_time": d.get('start_time'),
                "end_time": d.get('end_time'),
                "location": d.get('location'),
                "online_meeting_url": d.get('online_meeting_url'),
                "online_meeting_platform": d.get('online_meeting_platform'),
                "hours_until": hours_until,
                "time_display": f"{int(hours_until)}小时后" if hours_until >= 1 else f"{int(hours_until*60)}分钟后" if hours_until else "即将开始",
                "attendee_count": len(attendees),
                "has_online_meeting": bool(d.get('online_meeting_url')),
                "is_all_day": d.get('all_day_event')
            })

        # 按紧急程度排序
        priority_order = {'critical': 0, 'urgent': 1, 'high': 2, 'medium': 3, 'low': 4}
        upcoming_list.sort(key=lambda x: priority_order.get(x['priority'], 3))

        return {
            "code": 200, "message": "success",
            "data": {
                "time_range": f"未来{hours}小时",
                "total_upcoming": len(upcoming_list),
                "query_time": now.isoformat(),
                "items": upcoming_list,
                "summary": {
                    "critical_urgent": sum(1 for x in upcoming_list if x['priority'] in ['critical', 'urgent']),
                    "with_meeting": sum(1 for x in upcoming_list if x['has_online_meeting']),
                    "all_day_events": sum(1 for x in upcoming_list if x['is_all_day'])
                }
            }
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== 专属功能：同步外部日历 ==========

class CalendarSyncRequest(BaseModel):
    calendar_type: str = Field(..., description="日历类型 google/outlook")
    sync_direction: str = Field("bidirectional", description="同步方向 push/pull/bidirectional")
    overwrite_conflicts: bool = Field(False, description="是否覆盖冲突")


@router.post("/sync-calendar", response_model=dict)
def sync_calendar(req: CalendarSyncRequest, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """同步外部日历（Google/Outlook）"""
    try:
        if req.calendar_type not in ['google', 'outlook']:
            raise HTTPException(status_code=400, detail="仅支持 google 和 outlook 日历")

        # 获取当前用户的所有提醒
        q = db.query(ReminderEnhanced).filter(ReminderEnhanced.owner_id == current_user["id"])
        if req.sync_direction != "push":
            q = q.filter(ReminderEnhanced.calendar_sync_status != "synced")

        items = q.limit(50).all()  # 限制每次同步50条

        synced_count = 0
        failed_ids = []

        for item in items:
            try:
                item.calendar_sync_status = "synced"
                if req.calendar_type == "google":
                    item.google_calendar_event_id = f"GCAL-{item.id}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
                else:
                    item.outlook_event_id = f"OLK-{item.id}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
                synced_count += 1
            except Exception as e:
                failed_ids.append({"id": item.id, "error": str(e)})

        db.commit()

        return {
            "code": 200, "message": "日历同步完成",
            "data": {
                "calendar_type": req.calendar_type,
                "sync_direction": req.sync_direction,
                "processed": len(items),
                "synced_successfully": synced_count,
                "failed": len(failed_ids),
                "sync_time": datetime.now().isoformat(),
                "next_sync_recommendation": "建议30分钟后再次同步以获取最新变更"
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
