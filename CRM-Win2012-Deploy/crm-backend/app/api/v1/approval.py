from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import ApprovalRequest, ApprovalNode
from app.schemas import ApprovalRequestCreate, ApprovalAction

router = APIRouter(prefix="/api/approval", tags=["审批流程"])


@router.get("/list", response_model=dict)
def get_approval_list(
    page: int = 1, size: int = 20, status: Optional[int] = None,
    request_type: Optional[str] = None,
    db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)
):
    query = db.query(ApprovalRequest).filter(ApprovalRequest.requester_id == current_user["id"])
    if status is not None:
        query = query.filter(ApprovalRequest.status == status)
    if request_type:
        query = query.filter(ApprovalRequest.request_type == request_type)
    total = query.count()
    items = query.order_by(ApprovalRequest.create_time.desc()).offset((page - 1) * size).limit(size).all()
    result_items = []
    for item in items:
        d = item.to_dict()
        nodes = db.query(ApprovalNode).filter(ApprovalNode.request_id == item.id).order_by(ApprovalNode.node_order).all()
        d["nodes"] = [n.to_dict() for n in nodes]
        result_items.append(d)
    return {"code": 200, "message": "success", "data": {"total": total, "page": page, "size": size, "items": result_items}}


@router.get("/pending", response_model=dict)
def get_pending_approvals(
    page: int = 1, size: int = 20,
    db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)
):
    node_query = db.query(ApprovalNode).filter(
        ApprovalNode.approver_id == current_user["id"],
        ApprovalNode.status == 0
    )
    pending_node_ids = [n.request_id for n in node_query.all()]
    if not pending_node_ids:
        return {"code": 200, "message": "success", "data": {"total": 0, "page": page, "size": size, "items": []}}
    query = db.query(ApprovalRequest).filter(ApprovalRequest.id.in_(pending_node_ids))
    total = query.count()
    items = query.order_by(ApprovalRequest.create_time.desc()).offset((page - 1) * size).limit(size).all()
    result_items = []
    for item in items:
        d = item.to_dict()
        nodes = db.query(ApprovalNode).filter(ApprovalNode.request_id == item.id).order_by(ApprovalNode.node_order).all()
        d["nodes"] = [n.to_dict() for n in nodes]
        result_items.append(d)
    return {"code": 200, "message": "success", "data": {"total": total, "page": page, "size": size, "items": result_items}}


@router.post("/", response_model=dict)
def create_approval_request(request: ApprovalRequestCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    new_request = ApprovalRequest(
        title=request.title,
        content=request.content,
        request_type=request.request_type,
        related_id=request.related_id,
        related_type=request.related_type,
        requester_id=current_user["id"],
        status=0,
        current_node=1
    )
    db.add(new_request)
    db.flush()

    for idx, approver_id in enumerate(request.approver_ids, start=1):
        node = ApprovalNode(
            request_id=new_request.id,
            node_name=f"审批节点{idx}",
            approver_id=approver_id,
            node_order=idx,
            status=0
        )
        db.add(node)

    db.commit()
    db.refresh(new_request)
    return {"code": 200, "message": "审批申请创建成功", "data": new_request.to_dict()}


@router.post("/{request_id}/action", response_model=dict)
def approval_action(request_id: int, action: ApprovalAction, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    approval_request = db.query(ApprovalRequest).filter(ApprovalRequest.id == request_id).first()
    if not approval_request:
        raise HTTPException(status_code=404, detail="审批申请不存在")
    if approval_request.status != 0:
        raise HTTPException(status_code=400, detail="该申请已处理完毕")

    current_node_obj = db.query(ApprovalNode).filter(
        ApprovalNode.request_id == request_id,
        ApprovalNode.node_order == approval_request.current_node
    ).first()

    if not current_node_obj:
        raise HTTPException(status_code=400, detail="找不到当前审批节点")

    if current_node_obj.approver_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="您不是当前节点的审批人")

    if current_node_obj.status != 0:
        raise HTTPException(status_code=400, detail="当前节点已处理")

    current_node_obj.status = 1 if action.action == "approve" else 2
    current_node_obj.approval_time = datetime.now()
    current_node_obj.remark = action.remark

    if action.action == "reject":
        approval_request.status = 2
        approval_request.approval_result = action.remark or "审批拒绝"
        db.commit()
        return {"code": 200, "message": "审批已拒绝"}

    next_node = db.query(ApprovalNode).filter(
        ApprovalNode.request_id == request_id,
        ApprovalNode.node_order == approval_request.current_node + 1
    ).first()

    if next_node:
        approval_request.current_node += 1
    else:
        approval_request.status = 1
        approval_request.approval_result = "审批通过"
        _handle_approval_pass(db, approval_request)

    db.commit()
    return {"code": 200, "message": "审批操作成功"}


def _handle_approval_pass(db, approval_request):
    if approval_request.request_type == "quotation" and approval_request.related_id:
        from app.models import Quotation
        quotation = db.query(Quotation).filter(Quotation.id == approval_request.related_id).first()
        if quotation and quotation.status == 1:
            quotation.status = 2
    elif approval_request.request_type == "contract" and approval_request.related_id:
        from app.models import Contract
        contract = db.query(Contract).filter(Contract.id == approval_request.related_id).first()
        if contract and contract.status == 0:
            contract.status = 1


@router.post("/{request_id}/withdraw", response_model=dict)
def withdraw_approval_request(request_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    approval_request = db.query(ApprovalRequest).filter(ApprovalRequest.id == request_id).first()
    if not approval_request:
        raise HTTPException(status_code=404, detail="审批申请不存在")
    if approval_request.requester_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="只能撤回自己的申请")
    if approval_request.status != 0:
        raise HTTPException(status_code=400, detail="只能撤回待审批的申请")
    approval_request.status = 3
    db.commit()
    return {"code": 200, "message": "审批申请已撤回"}
