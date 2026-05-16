from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, func, desc
from typing import Optional, List
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.ticket import Ticket, TicketComment, TicketTemplate
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/ticket", tags=["工单管理"])


class TicketCreate(BaseModel):
    title: str
    description: Optional[str] = ""
    ticket_type: str = "question"
    priority: str = "normal"
    customer_id: Optional[int] = None
    customer_name: Optional[str] = ""
    contact_name: Optional[str] = ""
    contact_phone: Optional[str] = ""
    contact_email: Optional[str] = ""
    department: Optional[str] = ""
    source: str = "web"


class TicketUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    assignee_id: Optional[int] = None
    resolution: Optional[str] = None


class CommentCreate(BaseModel):
    content: str
    is_internal: bool = False


@router.get("/", response_model=dict)
def root():
    """工单模块根路径"""
    return {"code": 200, "message": "工单管理模块", "data": {"version": "1.0.0"}}


@router.get("/list", response_model=dict)
def get_ticket_list(
    page: int = 1,
    size: int = 20,
    keyword: Optional[str] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    ticket_type: Optional[str] = None,
    assignee_id: Optional[int] = None,
    creator_id: Optional[int] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取工单列表"""
    query = db.query(Ticket)
    
    if keyword:
        query = query.filter(
            or_(
                Ticket.title.contains(keyword),
                Ticket.description.contains(keyword),
                Ticket.customer_name.contains(keyword),
                Ticket.contact_name.contains(keyword)
            )
        )
    
    if status:
        query = query.filter(Ticket.status == status)
    if priority:
        query = query.filter(Ticket.priority == priority)
    if ticket_type:
        query = query.filter(Ticket.ticket_type == ticket_type)
    if assignee_id:
        query = query.filter(Ticket.assignee_id == assignee_id)
    if creator_id:
        query = query.filter(Ticket.creator_id == creator_id)
    
    if start_date:
        query = query.filter(Ticket.create_time >= start_date + " 00:00:00")
    if end_date:
        query = query.filter(Ticket.create_time <= end_date + " 23:59:59")
    
    total = query.count()
    items = query.order_by(desc(Ticket.create_time)).offset((page - 1) * size).limit(size).all()
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "items": [item.to_dict() for item in items],
            "total": total,
            "page": page,
            "size": size
        }
    }


@router.get("/my-tickets", response_model=dict)
def get_my_tickets(
    page: int = 1,
    size: int = 20,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取我的工单（我创建的+分配给我的）"""
    query = db.query(Ticket).filter(
        or_(
            Ticket.creator_id == current_user["id"],
            Ticket.assignee_id == current_user["id"]
        )
    )
    
    total = query.count()
    items = query.order_by(desc(Ticket.create_time)).offset((page - 1) * size).limit(size).all()
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "items": [item.to_dict() for item in items],
            "total": total,
            "page": page,
            "size": size
        }
    }


@router.post("/create", response_model=dict)
def create_ticket(
    ticket_data: TicketCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """创建工单"""
    sla_response_hours = 8
    sla_resolve_hours = 24
    
    template = db.query(TicketTemplate).filter(
        TicketTemplate.ticket_type == ticket_data.ticket_type,
        TicketTemplate.status == 1
    ).first()
    
    if template:
        sla_response_hours = template.sla_response_hours or 8
        sla_resolve_hours = template.sla_resolve_hours or 24
    
    now = datetime.now()
    ticket = Ticket(
        title=ticket_data.title,
        description=ticket_data.description,
        ticket_type=ticket_data.ticket_type,
        priority=ticket_data.priority,
        customer_id=ticket_data.customer_id,
        customer_name=ticket_data.customer_name,
        contact_name=ticket_data.contact_name,
        contact_phone=ticket_data.contact_phone,
        contact_email=ticket_data.contact_email,
        department=ticket_data.department,
        source=ticket_data.source,
        creator_id=current_user["id"],
        status="new",
        sla_response_deadline=now + timedelta(hours=sla_response_hours),
        sla_resolve_deadline=now + timedelta(hours=sla_resolve_hours)
    )
    
    if template and template.auto_assign_user_id:
        ticket.assignee_id = template.auto_assign_user_id
        ticket.status = "in_progress"
        ticket.actual_response_time = now
    
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    
    logger.info(f"用户{current_user['username']}创建工单: {ticket.id} - {ticket.title}")
    return {"code": 200, "message": "工单创建成功", "data": ticket.to_dict()}


@router.get("/{ticket_id}", response_model=dict)
def get_ticket_detail(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取工单详情（含评论）"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")
    
    comments = db.query(TicketComment).filter(
        TicketComment.ticket_id == ticket_id
    ).order_by(TicketComment.create_time).all()
    
    result = ticket.to_dict()
    result["comments"] = [c.to_dict() for c in comments]
    
    return {"code": 200, "message": "success", "data": result}


@router.put("/{ticket_id}", response_model=dict)
def update_ticket(
    ticket_id: int,
    ticket_data: TicketUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """更新工单"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")
    
    now = datetime.now()
    
    if ticket_data.title is not None:
        ticket.title = ticket_data.title
    if ticket_data.description is not None:
        ticket.description = ticket_data.description
    if ticket_data.priority is not None:
        ticket.priority = ticket_data.priority
    
    if ticket_data.status is not None:
        old_status = ticket.status
        ticket.status = ticket_data.status
        
        if old_status == "new" and ticket_data.status == "in_progress":
            ticket.actual_response_time = now
        elif ticket_data.status in ["resolved", "closed"]:
            ticket.actual_resolve_time = now
        if ticket_data.status == "closed":
            ticket.closed_at = now
            ticket.closed_by = current_user["id"]
    
    if ticket_data.assignee_id is not None:
        ticket.assignee_id = ticket_data.assignee_id
        if ticket.status == "new":
            ticket.status = "in_progress"
            ticket.actual_response_time = now
    
    if ticket_data.resolution is not None:
        ticket.resolution = ticket_data.resolution
    
    db.commit()
    logger.info(f"用户{current_user['username']}更新工单{ticket_id}")
    return {"code": 200, "message": "更新成功", "data": ticket.to_dict()}


@router.post("/{ticket_id}/comments", response_model=dict)
def add_comment(
    ticket_id: int,
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """添加工单评论"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")
    
    comment = TicketComment(
        ticket_id=ticket_id,
        user_id=current_user["id"],
        content=comment_data.content,
        is_internal=comment_data.is_internal
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    
    logger.info(f"用户{current_user['username']}评论工单{ticket_id}")
    return {"code": 200, "message": "评论成功", "data": comment.to_dict()}


@router.post("/{ticket_id}/satisfaction", response_model=dict)
def submit_satisfaction(
    ticket_id: int,
    satisfaction_data: dict,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """提交满意度评价"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")
    
    score = satisfaction_data.get("satisfaction", 0)
    comment = satisfaction_data.get("satisfaction_comment", "")
    
    if score < 1 or score > 5:
        raise HTTPException(status_code=400, detail="满意度评分必须在1-5之间")
    
    ticket.satisfaction = score
    ticket.satisfaction_comment = comment
    db.commit()
    
    logger.info(f"工单{ticket_id}收到满意度评分: {score}")
    return {"code": 200, "message": "评价成功"}


@router.get("/stats/overview", response_model=dict)
def get_ticket_stats(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """工单统计概览"""
    now = datetime.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_ago = now - timedelta(days=7)
    month_ago = now - timedelta(days=30)
    
    base_query = db.query(Ticket)
    
    stats = {
        "total": base_query.count(),
        "new": base_query.filter(Ticket.status == "new").count(),
        "in_progress": base_query.filter(Ticket.status == "in_progress").count(),
        "waiting_customer": base_query.filter(Ticket.status == "waiting_customer").count(),
        "resolved": base_query.filter(Ticket.status == "resolved").count(),
        "closed": base_query.filter(Ticket.status == "closed").count(),
        
        "today_new": base_query.filter(Ticket.create_time >= today_start).count(),
        "week_new": base_query.filter(Ticket.create_time >= week_ago).count(),
        "month_new": base_query.filter(Ticket.create_time >= month_ago).count(),
        
        "today_closed": base_query.filter(
            Ticket.closed_at >= today_start,
            Ticket.closed_at.isnot(None)
        ).count(),
        
        "avg_satisfaction": 0,
        "sla_breached_count": 0,
        
        "by_type": {},
        "by_priority": {}
    }
    
    resolved_tickets = base_query.filter(
        Ticket.satisfaction > 0,
        Ticket.satisfaction.isnot(None)
    ).all()
    
    if resolved_tickets:
        avg = sum(t.satisfaction for t in resolved_tickets) / len(resolved_tickets)
        stats["avg_satisfaction"] = round(avg, 2)
    
    stats["sla_breached_count"] = base_query.filter(
        Ticket.status.in_(["new", "in_progress"]),
        Ticket.sla_resolve_deadline < now
    ).count()
    
    type_stats = db.query(
        Ticket.ticket_type,
        func.count(Ticket.id)
    ).group_by(Ticket.ticket_type).all()
    
    for t, count in type_stats:
        stats["by_type"][t] = count
    
    priority_stats = db.query(
        Ticket.priority,
        func.count(Ticket.id)
    ).group_by(Ticket.priority).all()
    
    for p, count in priority_stats:
        stats["by_priority"][p] = count
    
    return {"code": 200, "message": "success", "data": stats}


@router.get("/templates", response_model=dict)
def get_templates(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取工单模板列表"""
    templates = db.query(TicketTemplate).filter(TicketTemplate.status == 1).all()
    return {
        "code": 200,
        "message": "success",
        "data": [t.to_dict() for t in templates]
    }


@router.delete("/{ticket_id}", response_model=dict)
def delete_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """删除工单（仅允许删除新建状态的工单）"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")
    
    if ticket.status != "new":
        raise HTTPException(status_code=400, detail="只能删除新建状态的工单")
    
    db.delete(ticket)
    db.commit()
    
    logger.info(f"用户{current_user['username']}删除工单{ticket_id}")
    return {"code": 200, "message": "删除成功"}
