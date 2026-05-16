from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import Optional, List, Any

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.approval import ApprovalWorkflow, ApprovalRecord, ApprovalHistory
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/approval-workflow", tags=["审批流程"])


class WorkflowCreate(BaseModel):
    name: str
    workflow_type: str
    description: Optional[str] = None
    nodes: Optional[List[Any]] = None
    edges: Optional[List[Any]] = None
    is_active: int = 1


@router.get("/list", response_model=dict)
def get_workflow_list(
    workflow_type: Optional[str] = None,
    is_active: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    query = db.query(ApprovalWorkflow)

    if workflow_type:
        query = query.filter(ApprovalWorkflow.workflow_type == workflow_type)
    if is_active is not None:
        query = query.filter(ApprovalWorkflow.is_active == is_active)

    items = query.order_by(ApprovalWorkflow.create_time.desc()).all()
    return {"code": 200, "message": "success", "data": [i.to_dict() for i in items]}


@router.get("/pending-list", response_model=dict)
def get_pending_list(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    records = db.query(ApprovalRecord).filter(
        ApprovalRecord.status == "pending"
    ).order_by(ApprovalRecord.create_time.desc()).all()
    return {"code": 200, "message": "success", "data": [r.to_dict() for r in records]}


@router.get("/history", response_model=dict)
def get_history(
    page: int = 1,
    size: int = 20,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    records = db.query(ApprovalRecord).filter(
        ApprovalRecord.status.in_(["approved", "rejected"])
    ).order_by(ApprovalRecord.update_time.desc()).offset((page - 1) * size).limit(size).all()
    total = db.query(ApprovalRecord).filter(
        ApprovalRecord.status.in_(["approved", "rejected"])
    ).count()
    return {
        "code": 200,
        "message": "success",
        "data": {
            "total": total,
            "page": page,
            "size": size,
            "items": [r.to_dict() for r in records]
        }
    }


@router.get("/{workflow_id}", response_model=dict)
def get_workflow_detail(
    workflow_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    workflow = db.query(ApprovalWorkflow).filter(ApprovalWorkflow.id == workflow_id).first()
    if not workflow:
        raise HTTPException(status_code=404, detail="流程不存在")
    return {"code": 200, "message": "success", "data": workflow.to_dict()}


@router.post("/", response_model=dict)
def create_workflow(
    workflow_data: WorkflowCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="无权限")

    workflow = ApprovalWorkflow(
        name=workflow_data.name,
        workflow_type=workflow_data.workflow_type,
        description=workflow_data.description,
        nodes=workflow_data.nodes or [],
        edges=workflow_data.edges or [],
        is_active=workflow_data.is_active
    )
    db.add(workflow)
    db.commit()
    db.refresh(workflow)

    logger.info(f"用户 {current_user.get('username')} 创建审批流程: {workflow_data.name}")
    return {"code": 200, "message": "创建成功", "data": workflow.to_dict()}


@router.put("/{workflow_id}", response_model=dict)
def update_workflow(
    workflow_id: int,
    name: Optional[str] = None,
    description: Optional[str] = None,
    nodes: Optional[list] = None,
    edges: Optional[list] = None,
    is_active: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="无权限")

    workflow = db.query(ApprovalWorkflow).filter(ApprovalWorkflow.id == workflow_id).first()
    if not workflow:
        raise HTTPException(status_code=404, detail="流程不存在")

    if name is not None:
        workflow.name = name
    if description is not None:
        workflow.description = description
    if nodes is not None:
        workflow.nodes = nodes
    if edges is not None:
        workflow.edges = edges
    if is_active is not None:
        workflow.is_active = is_active

    db.commit()
    db.refresh(workflow)

    return {"code": 200, "message": "更新成功", "data": workflow.to_dict()}


@router.delete("/{workflow_id}", response_model=dict)
def delete_workflow(
    workflow_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="仅管理员可删除")

    workflow = db.query(ApprovalWorkflow).filter(ApprovalWorkflow.id == workflow_id).first()
    if not workflow:
        raise HTTPException(status_code=404, detail="流程不存在")

    db.delete(workflow)
    db.commit()
    return {"code": 200, "message": "删除成功"}


@router.post("/submit", response_model=dict)
def submit_for_approval(
    business_type: str,
    business_id: int,
    business_no: str,
    apply_reason: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    workflow = db.query(ApprovalWorkflow).filter(
        ApprovalWorkflow.workflow_type == business_type,
        ApprovalWorkflow.is_active == 1
    ).first()

    if not workflow:
        return {"code": 200, "message": "无需审批", "data": None}

    first_node = workflow.nodes[0] if workflow.nodes else {}

    record = ApprovalRecord(
        workflow_id=workflow.id,
        business_type=business_type,
        business_id=business_id,
        business_no=business_no,
        current_node=first_node.get("id", "start"),
        applicant_id=current_user["id"],
        apply_reason=apply_reason,
        status="pending"
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    logger.info(f"用户 {current_user.get('username')} 提交审批: {business_no}")

    return {"code": 200, "message": "提交成功", "data": record.to_dict()}


@router.get("/pending/list", response_model=dict)
def get_pending_approvals(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    records = db.query(ApprovalRecord).filter(
        ApprovalRecord.status == "pending"
    ).order_by(ApprovalRecord.create_time.desc()).all()

    return {"code": 200, "message": "success", "data": [r.to_dict() for r in records]}


@router.post("/approve/{record_id}", response_model=dict)
def approve(
    record_id: int,
    comment: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    record = db.query(ApprovalRecord).filter(ApprovalRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="审批记录不存在")

    history = ApprovalHistory(
        record_id=record_id,
        node_id=record.current_node,
        node_name=record.current_node,
        approver_id=current_user["id"],
        action="approve",
        comment=comment,
        result="approved"
    )
    db.add(history)

    record.status = "approved"
    db.commit()

    logger.info(f"用户 {current_user.get('username')} 审批通过: {record.business_no}")

    return {"code": 200, "message": "审批通过", "data": record.to_dict()}


@router.post("/reject/{record_id}", response_model=dict)
def reject(
    record_id: int,
    comment: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    record = db.query(ApprovalRecord).filter(ApprovalRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="审批记录不存在")

    history = ApprovalHistory(
        record_id=record_id,
        node_id=record.current_node,
        node_name=record.current_node,
        approver_id=current_user["id"],
        action="reject",
        comment=comment,
        result="rejected"
    )
    db.add(history)

    record.status = "rejected"
    db.commit()

    logger.info(f"用户 {current_user.get('username')} 审批拒绝: {record.business_no}")

    return {"code": 200, "message": "已拒绝", "data": record.to_dict()}


@router.get("/history/{record_id}", response_model=dict)
def get_approval_history(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    history = db.query(ApprovalHistory).filter(
        ApprovalHistory.record_id == record_id
    ).order_by(ApprovalHistory.create_time.desc()).all()

    return {"code": 200, "message": "success", "data": [h.to_dict() for h in history]}
