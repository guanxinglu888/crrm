from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, date, timedelta

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.task import Task, TaskFollowRecord
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/task", tags=["任务管理"])


class TaskCreate(BaseModel):
    title: str
    content: Optional[str] = None
    task_type: str = "normal"
    priority: str = "medium"
    owner_id: Optional[int] = None
    assignee_id: Optional[int] = None
    due_date: Optional[str] = None
    related_type: Optional[str] = None
    related_id: Optional[int] = None
    reminder_enabled: int = 1
    reminder_minutes: int = 30
    location: Optional[str] = None


@router.get("/", response_model=dict)
@router.get("/list", response_model=dict)
def get_task_list(
    page: int = 1,
    size: int = 20,
    keyword: Optional[str] = None,
    status: Optional[int] = None,
    priority: Optional[str] = None,
    task_type: Optional[str] = None,
    owner_id: Optional[int] = None,
    related_type: Optional[str] = None,
    related_id: Optional[int] = None,
    due_today: Optional[bool] = None,
    overdue: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    from sqlalchemy import or_
    query = db.query(Task)

    if keyword:
        query = query.filter(
            or_(
                Task.title.like(f"%{keyword}%"),
                Task.content.like(f"%{keyword}%")
            )
        )
    if status is not None:
        query = query.filter(Task.status == status)
    if priority:
        query = query.filter(Task.priority == priority)
    if task_type:
        query = query.filter(Task.task_type == task_type)
    if related_type:
        query = query.filter(Task.related_type == related_type)
    if related_id:
        query = query.filter(Task.related_id == related_id)
    if due_today:
        today = date.today()
        query = query.filter(
            Task.due_date >= datetime.combine(today, datetime.min.time()),
            Task.due_date < datetime.combine(today + timedelta(days=1), datetime.min.time()),
            Task.status.in_([0, 1])
        )
    if overdue:
        query = query.filter(
            Task.due_date < datetime.now(),
            Task.status.in_([0, 1])
        )
    if current_user["role"] == "sales":
        query = query.filter(
            or_(
                Task.owner_id == current_user["id"],
                Task.assignee_id == current_user["id"]
            )
        )

    total = query.count()
    items = query.order_by(Task.create_time.desc()).offset((page - 1) * size).limit(size).all()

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


@router.get("/stats", response_model=dict)
def get_task_stats(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    query = db.query(Task)
    if current_user["role"] == "sales":
        query = query.filter(Task.owner_id == current_user["id"])

    total = query.count()
    pending = query.filter(Task.status == 0).count()
    in_progress = query.filter(Task.status == 1).count()
    completed = query.filter(Task.status == 2).count()

    today = date.today()
    today_deadline = datetime.combine(today, datetime.max.time())
    due_today = query.filter(
        Task.due_date <= today_deadline,
        Task.status.in_([0, 1])
    ).count()

    overdue = query.filter(
        Task.due_date < datetime.now(),
        Task.status.in_([0, 1])
    ).count()

    return {
        "code": 200,
        "message": "success",
        "data": {
            "total": total,
            "pending": pending,
            "in_progress": in_progress,
            "completed": completed,
            "due_today": due_today,
            "overdue": overdue
        }
    }


@router.get("/my", response_model=dict)
def get_my_tasks(
    status: Optional[int] = None,
    days: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    query = db.query(Task).filter(
        Task.owner_id == current_user["id"]
    )

    if status is not None:
        query = query.filter(Task.status == status)

    end_date = datetime.now() + timedelta(days=days)
    query = query.filter(
        (Task.due_date <= end_date) | (Task.status.in_([0, 1]))
    )

    items = query.order_by(Task.due_date.asc()).limit(50).all()
    return {
        "code": 200,
        "message": "success",
        "data": [item.to_dict() for item in items]
    }


@router.post("/batch-create", response_model=dict)
def batch_create_tasks(
    tasks: list,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    created = 0
    for task_data in tasks:
        try:
            new_task = Task(
                title=task_data.get("title", ""),
                content=task_data.get("content"),
                task_type=task_data.get("task_type", "normal"),
                priority=task_data.get("priority", "medium"),
                owner_id=task_data.get("owner_id") or current_user["id"],
                assignee_id=task_data.get("assignee_id"),
                creator_id=current_user["id"],
                related_type=task_data.get("related_type"),
                related_id=task_data.get("related_id"),
                reminder_enabled=task_data.get("reminder_enabled", 1),
                location=task_data.get("location"),
                status=0
            )
            due_date = task_data.get("due_date")
            if due_date:
                try:
                    new_task.due_date = datetime.fromisoformat(due_date.replace('Z', '+00:00'))
                except:
                    new_task.due_date = datetime.strptime(due_date, "%Y-%m-%d")
            db.add(new_task)
            created += 1
        except Exception as e:
            logger.warning(f"批量创建任务失败: {str(e)}")
            continue
    db.commit()
    return {"code": 200, "message": f"成功创建{created}个任务", "data": {"created": created}}


@router.get("/{task_id}", response_model=dict)
def get_task_detail(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    result = task.to_dict()
    records = db.query(TaskFollowRecord).filter(
        TaskFollowRecord.task_id == task_id
    ).order_by(TaskFollowRecord.create_time.desc()).all()
    result["follow_records"] = [r.to_dict() for r in records]

    return {"code": 200, "message": "success", "data": result}


@router.post("/", response_model=dict)
def create_task(
    task_data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    new_task = Task(
        title=task_data.title,
        content=task_data.content,
        task_type=task_data.task_type,
        priority=task_data.priority,
        owner_id=task_data.owner_id or current_user["id"],
        assignee_id=task_data.assignee_id,
        creator_id=current_user["id"],
        related_type=task_data.related_type,
        related_id=task_data.related_id,
        reminder_enabled=task_data.reminder_enabled,
        reminder_minutes=task_data.reminder_minutes,
        location=task_data.location,
        status=0
    )

    if task_data.due_date:
        try:
            new_task.due_date = datetime.fromisoformat(task_data.due_date.replace('Z', '+00:00'))
        except:
            try:
                new_task.due_date = datetime.strptime(task_data.due_date, "%Y-%m-%d %H:%M:%S")
            except:
                new_task.due_date = datetime.strptime(task_data.due_date, "%Y-%m-%d")

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    logger.info(f"用户 {current_user.get('username')} 创建任务: {task_data.title}")

    return {"code": 200, "message": "任务创建成功", "data": new_task.to_dict()}


@router.put("/{task_id}", response_model=dict)
def update_task(
    task_id: int,
    title: Optional[str] = None,
    content: Optional[str] = None,
    task_type: Optional[str] = None,
    priority: Optional[str] = None,
    status: Optional[int] = None,
    owner_id: Optional[int] = None,
    assignee_id: Optional[int] = None,
    due_date: Optional[str] = None,
    reminder_enabled: Optional[int] = None,
    reminder_minutes: Optional[int] = None,
    location: Optional[str] = None,
    completion_note: Optional[str] = None,
    result: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    if current_user["role"] not in ["admin", "sales_manager"] and task.owner_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="无权限修改此任务")

    if title is not None:
        task.title = title
    if content is not None:
        task.content = content
    if task_type is not None:
        task.task_type = task_type
    if priority is not None:
        task.priority = priority
    if status is not None:
        task.status = status
        if status == 2:
            task.completed_date = datetime.now()
    if owner_id is not None:
        task.owner_id = owner_id
    if assignee_id is not None:
        task.assignee_id = assignee_id
    if due_date is not None:
        try:
            task.due_date = datetime.fromisoformat(due_date.replace('Z', '+00:00'))
        except:
            try:
                task.due_date = datetime.strptime(due_date, "%Y-%m-%d %H:%M:%S")
            except:
                task.due_date = datetime.strptime(due_date, "%Y-%m-%d")
    if reminder_enabled is not None:
        task.reminder_enabled = reminder_enabled
    if reminder_minutes is not None:
        task.reminder_minutes = reminder_minutes
    if location is not None:
        task.location = location
    if completion_note is not None:
        task.completion_note = completion_note
    if result is not None:
        task.result = result

    db.commit()
    db.refresh(task)

    logger.info(f"用户 {current_user.get('username')} 更新任务: {task.title}")

    return {"code": 200, "message": "任务更新成功", "data": task.to_dict()}


@router.delete("/{task_id}", response_model=dict)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    if current_user["role"] not in ["admin", "sales_manager"] and task.owner_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="无权限删除此任务")

    db.query(TaskFollowRecord).filter(TaskFollowRecord.task_id == task_id).delete()
    db.delete(task)
    db.commit()

    logger.info(f"用户 {current_user.get('username')} 删除任务: {task.title}")

    return {"code": 200, "message": "任务删除成功"}


@router.post("/{task_id}/complete", response_model=dict)
def complete_task(
    task_id: int,
    completion_note: Optional[str] = None,
    result: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    task.status = 2
    task.completed_date = datetime.now()
    if completion_note:
        task.completion_note = completion_note
    if result:
        task.result = result

    db.commit()
    db.refresh(task)

    logger.info(f"用户 {current_user.get('username')} 完成任务: {task.title}")

    return {"code": 200, "message": "任务已完成", "data": task.to_dict()}


@router.post("/{task_id}/checkin", response_model=dict)
def check_in(
    task_id: int,
    latitude: Optional[str] = None,
    longitude: Optional[str] = None,
    photo: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    task.check_in_time = datetime.now()
    if latitude:
        task.latitude = latitude
    if longitude:
        task.longitude = longitude
    if photo:
        task.check_in_photo = photo

    if task.status == 0:
        task.status = 1

    db.commit()
    db.refresh(task)

    logger.info(f"用户 {current_user.get('username')} 签到任务: {task.title}")

    return {"code": 200, "message": "签到成功", "data": task.to_dict()}


@router.post("/{task_id}/follow", response_model=dict)
def add_follow_record(
    task_id: int,
    content: str,
    follow_type: str = "note",
    attachment: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    record = TaskFollowRecord(
        task_id=task_id,
        content=content,
        follow_type=follow_type,
        follow_by=current_user["id"],
        attachment=attachment
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    logger.info(f"用户 {current_user.get('username')} 添加任务跟进: {task.title}")

    return {"code": 200, "message": "跟进记录添加成功", "data": record.to_dict()}
