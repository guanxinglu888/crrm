"""
增强版交付管理 API 路由模块

基于 DeliveryEnhanced 模型，支持33个扩展专业字段。
提供项目管理、进度跟踪、风险控制等完整功能。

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
from app.models.all_enhanced_core_models import DeliveryEnhanced
from app.schemas.delivery_schema_enhanced import (
    DeliveryCreate, DeliveryUpdate, DeliveryResponse
)

router = APIRouter(prefix="/api/enhanced/delivery", tags=["交付增强管理"])


def _check_owner(item: DeliveryEnhanced, current_user: dict):
    if current_user["role"] not in ["admin", "sales_manager"]:
        if hasattr(item, 'owner_id') and item.owner_id != current_user["id"]:
            raise HTTPException(status_code=403, detail="权限不足")


def _escape_like(keyword: str) -> str:
    return keyword.replace('%', '\\%').replace('_', '\\_')


# ========== 列表查询 ==========

@router.get("/", response_model=dict)
@router.get("/list", response_model=dict)
def get_delivery_list(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    keyword: Optional[str] = None,
    status: Optional[int] = None,
    delivery_type: Optional[str] = None,
    contract_id: Optional[int] = None,
    priority: Optional[str] = None,
    risk_level: Optional[str] = None,
    phase: Optional[str] = None,
    min_progress: Optional[int] = Query(None, ge=0, le=100),
    max_progress: Optional[int] = Query(None, ge=0, le=100),
    sort_field: Optional[str] = None,
    sort_order: Optional[str] = "desc",
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """增强版交付列表查询 - 支持项目进度、风险等级等多维筛选"""
    try:
        query = db.query(DeliveryEnhanced)

        if keyword:
            escaped = _escape_like(keyword)
            query = query.filter(
                or_(
                    DeliveryEnhanced.delivery_no.like(f"%{escaped}%", escape='\\'),
                    DeliveryEnhanced.remark.like(f"%{escaped}%", escape='\\')
                )
            )

        if status is not None:
            query = query.filter(DeliveryEnhanced.status == status)
        if delivery_type:
            query = query.filter(DeliveryEnhanced.delivery_type == delivery_type)
        if contract_id:
            query = query.filter(DeliveryEnhanced.contract_id == contract_id)
        if priority:
            query = query.filter(DeliveryEnhanced.priority == priority)
        if risk_level:
            query = query.filter(DeliveryEnhanced.risk_level == risk_level)
        if phase:
            query = query.filter(DeliveryEnhanced.delivery_phase == phase)
        if min_progress is not None:
            query = query.filter(DeliveryEnhanced.progress_percentage >= min_progress)
        if max_progress is not None:
            query = query.filter(DeliveryEnhanced.progress_percentage <= max_progress)

        if current_user["role"] == "sales":
            query = query.filter(DeliveryEnhanced.owner_id == current_user["id"])

        total = query.count()

        valid_sorts = ['create_time', 'update_time', 'progress_percentage', 'planned_end_date',
                       'priority', 'risk_level', 'quality_score']
        if sort_field in valid_sorts:
            col = getattr(DeliveryEnhanced, sort_field)
            query = query.order_by(asc(col) if sort_order == "asc" else desc(col))
        else:
            query = query.order_by(desc(DeliveryEnhanced.create_time))

        items = query.offset((page - 1) * size).limit(size).all()

        # 聚合统计
        stats_q = db.query(DeliveryEnhanced)
        if current_user["role"] == "sales":
            stats_q = stats_q.filter(DeliveryEnhanced.owner_id == current_user["id"])

        by_status = dict(stats_q.with_entities(
            DeliveryEnhanced.status, func.count(DeliveryEnhanced.id)
        ).group_by(DeliveryEnhanced.status).all())

        by_phase = {}
        for p, c in stats_q.with_entities(
            DeliveryEnhanced.delivery_phase, func.count(DeliveryEnhanced.id)
        ).group_by(DeliveryEnhanced.delivery_phase).all():
            by_phase[p or "未设置"] = c

        by_risk = {}
        for r, c in stats_q.with_entities(
            DeliveryEnhanced.risk_level, func.count(DeliveryEnhanced.id)
        ).group_by(DeliveryEnhanced.risk_level).all():
            by_risk[r or "未评估"] = c

        avg_progress = stats_q.with_entities(
            func.avg(DeliveryEnhanced.progress_percentage)
        ).scalar() or 0

        # 延期项目数
        delayed = stats_q.filter(
            and_(
                DeliveryEnhanced.actual_end_date.is_(None),
                DeliveryEnhanced.planned_end_date < date.today(),
                DeliveryEnhanced.status.in_([0, 1])
            )
        ).count()

        return {
            "code": 200,
            "message": "success",
            "data": {
                "total": total, "page": page, "size": size,
                "items": [item.to_dict() for item in items],
                "stats": {
                    "by_status": by_status,
                    "by_phase": by_phase,
                    "by_risk_level": by_risk,
                    "average_progress": round(float(avg_progress), 1),
                    "delayed_projects": delayed
                }
            }
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


# ========== 详情 ==========

@router.get("/{item_id}", response_model=dict)
def get_delivery_detail(item_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """获取交付详情，包含里程碑和风险项"""
    try:
        item = db.query(DeliveryEnhanced).filter(DeliveryEnhanced.id == item_id).first()
        if not item:
            raise HTTPException(status_code=404, detail="交付记录不存在")
        _check_owner(item, current_user)

        data = item.to_dict()
        # 解析JSON字段
        for f in ['milestones', 'risk_items', 'issues_list', 'deliverables_list', 'team_members']:
            if data.get(f):
                try:
                    data[f] = json.loads(data[f]) if isinstance(data[f], str) else data[f]
                except:
                    pass

        return {"code": 200, "message": "success", "data": data}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== 创建 ==========

@router.post("/", response_model=dict)
def create_delivery(item: DeliveryCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """创建交付项目"""
    try:
        d = item.model_dump()
        d['owner_id'] = current_user["id"]
        if not d.get('delivery_no'):
            d['delivery_no'] = f"DEL-{datetime.now().strftime('%Y%m%d%H%M%S')}"

        for jf in ['milestones', 'risk_items', 'issues_list', 'deliverables_list', 'team_members']:
            if jf in d and isinstance(d[jf], list):
                d[jf] = json.dumps(d[jf], ensure_ascii=False)

        new_item = DeliveryEnhanced(**d)
        db.add(new_item)
        db.commit()
        db.refresh(new_item)

        return {"code": 200, "message": "创建成功", "data": new_item.to_dict()}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"创建失败: {str(e)}")


# ========== 更新 ==========

@router.put("/{item_id}", response_model=dict)
def update_delivery(item_id: int, item: DeliveryUpdate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """更新交付项目"""
    try:
        db_item = db.query(DeliveryEnhanced).filter(DeliveryEnhanced.id == item_id).first()
        if not db_item:
            raise HTTPException(status_code=404, detail="不存在")
        _check_owner(db_item, current_user)

        update_data = item.model_dump(exclude_unset=True)
        for jf in ['milestones', 'risk_items', 'issues_list', 'deliverables_list', 'team_members']:
            if jf in update_data and isinstance(update_data[jf], list):
                update_data[jf] = json.dumps(update_data[jf], ensure_ascii=False)

        for k, v in update_data.items():
            setattr(db_item, k, v)

        db.commit()
        db.refresh(db_item)
        return {"code": 200, "message": "更新成功", "data": db_item.to_dict()}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新失败: {str(e)}")


# ========== 删除 ==========

@router.delete("/{item_id}", response_model=dict)
def delete_delivery(item_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    try:
        item = db.query(DeliveryEnhanced).filter(DeliveryEnhanced.id == item_id).first()
        if not item:
            raise HTTPException(status_code=404, detail="不存在")
        _check_owner(item, current_user)
        db.delete(item)
        db.commit()
        return {"code": 200, "message": "删除成功", "data": {"deleted_id": item_id}}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ========== 批量操作 ==========

class DeliveryBatchRequest(BaseModel):
    operation: str
    ids: List[int]
    params: Optional[Dict[str, Any]] = None


@router.post("/batch", response_model=dict)
def batch_operation(request: DeliveryBatchRequest, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    try:
        q = db.query(DeliveryEnhanced).filter(DeliveryEnhanced.id.in_(request.ids))
        if current_user["role"] == "sales":
            q = q.filter(DeliveryEnhanced.owner_id == current_user["id"])
        items = q.all()
        if not items:
            raise HTTPException(status_code=404, detail="无匹配记录")

        ok, fail = 0, []
        if request.operation == "delete":
            for i in items:
                try:
                    db.delete(i); ok += 1
                except Exception as e:
                    fail.append({"id": i.id, "error": str(e)})
            db.commit()
        elif request.operation == "export":
            return {"code": 200, "message": "导出完成", "data": {"total": len(items), "items": [i.to_dict() for i in items]}}
        elif request.operation == "change_phase":
            phase = (request.params or {}).get("phase")
            if not phase:
                raise HTTPException(status_code=400, detail="缺少phase参数")
            for i in items:
                try:
                    i.delivery_phase = phase; ok += 1
                except Exception as e:
                    fail.append({"id": i.id, "error": str(e)})
            db.commit()
        else:
            raise HTTPException(status_code=400, detail=f"不支持的操作: {request.operation}")

        return {"code": 200, "message": f"批量{request.operation}完成", "data": {"total": len(request.ids), "success": ok, "failed": len(fail), "failed_details": fail}}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ========== 统计分析 ==========

@router.get("/stats", response_model=dict)
def get_delivery_stats(period: Optional[str] = None, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """交付项目统计分析 - 进度、质量、风险多维度分析"""
    try:
        base = db.query(DeliveryEnhanced)
        if current_user["role"] == "sales":
            base = base.filter(DeliveryEnhanced.owner_id == current_user["id"])
        if period:
            days = {"week": 7, "month": 30, "quarter": 90, "year": 365}
            base = base.filter(DeliveryEnhanced.create_time >= datetime.now() - timedelta(days=days.get(period, 30)))

        total = base.count()

        # 阶段分布
        by_phase = {}
        for p, c in base.with_entities(DeliveryEnhanced.delivery_phase, func.count(DeliveryEnhanced.id)).group_by(DeliveryEnhanced.delivery_phase).all():
            by_phase[p or "未设置"] = c

        # 风险分布
        by_risk = {}
        for r, c in base.with_entities(DeliveryEnhanced.risk_level, func.count(DeliveryEnhanced.id)).group_by(DeliveryEnhanced.risk_level).all():
            by_risk[r or "未评估"] = c

        # 进度分布
        prog_ranges = {
            "0-20%": base.filter(DeliveryEnhanced.progress_percentage.between(0, 20)).count(),
            "21-40%": base.filter(DeliveryEnhanced.progress_percentage.between(21, 40)).count(),
            "41-60%": base.filter(DeliveryEnhanced.progress_percentage.between(41, 60)).count(),
            "61-80%": base.filter(DeliveryEnhanced.progress_percentage.between(61, 80)).count(),
            "81-100%": base.filter(DeliveryEnhanced.progress_percentage.between(81, 100)).count(),
        }

        avg_prog = base.with_entities(func.avg(DeliveryEnhanced.progress_percentage)).scalar() or 0
        avg_quality = base.with_entities(func.avg(DeliveryEnhanced.quality_score)).scalar() or 0
        avg_satisfaction = base.with_entities(func.avg(DeliveryEnhanced.customer_satisfaction_score)).scalar() or 0

        # 延期统计
        on_time = base.filter(DeliveryEnhanced.status == 2).count()
        delayed = base.filter(
            and_(DeliveryEnhanced.planned_end_date < date.today(), DeliveryEnhanced.status.in_([0, 1]))
        ).count()

        return {
            "code": 200, "message": "success",
            "data": {
                "summary": {"total_projects": total, "on_time": on_time, "delayed": delayed, "on_time_rate": f"{round(on_time/(on_time+delayed)*100, 2) if (on_time+delayed) > 0 else 0}%"},
                "distribution": {"by_phase": by_phase, "by_risk_level": by_risk, "by_progress": prog_ranges},
                "quality_metrics": {"avg_progress": round(float(avg_prog), 1), "avg_quality_score": round(float(avg_quality), 1), "avg_satisfaction": round(float(avg_satisfaction), 1)}
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== 高级搜索 ==========

@router.post("/search", response_model=dict)
def advanced_search(filters: Dict[str, Any] = Body(...), page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100),
                     db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    try:
        q = db.query(DeliveryEnhanced)
        if current_user["role"] == "sales":
            q = q.filter(DeliveryEnhanced.owner_id == current_user["id"])

        logic = filters.get("logic", "and").lower()
        conds = filters.get("conditions", [])
        exprs = []
        for c in conds:
            fld = c.get("field"); op = c.get("operator", "exact"); val = c.get("value")
            vals = c.get("values"); mn = c.get("min"); mx = c.get("max")
            if not hasattr(DeliveryEnhanced, fld):
                continue
            col = getattr(DeliveryEnhanced, fld)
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
        if sc and hasattr(DeliveryEnhanced, sc.get("field")):
            col = getattr(DeliveryEnhanced, sc["field"])
            q = q.order_by(asc(col) if sc.get("order") == "asc" else desc(col))
        else:
            q = q.order_by(desc(DeliveryEnhanced.create_time))

        total = q.count()
        items = q.offset((page-1)*size).limit(size).all()
        return {"code": 200, "message": "success", "data": {"total": total, "page": page, "size": size, "items": [i.to_dict() for i in items]}}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== 专属功能：更新进度 ==========

class ProgressUpdateRequest(BaseModel):
    progress_percentage: int = Field(..., ge=0, le=100)
    note: Optional[str] = None
    actual_start_date: Optional[date] = None
    actual_end_date: Optional[date] = None


@router.post("/{item_id}/update-progress", response_model=dict)
def update_progress(item_id: int, req: ProgressUpdateRequest, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """更新项目进度并自动计算偏差"""
    try:
        item = db.query(DeliveryEnhanced).filter(DeliveryEnhanced.id == item_id).first()
        if not item:
            raise HTTPException(status_code=404, detail="不存在")
        _check_owner(item, current_user)

        old_progress = item.progress_percentage or 0
        item.progress_percentage = req.progress_percentage
        if req.note:
            item.status_note = req.note
        if req.actual_start_date:
            item.actual_start_date = req.actual_start_date
        if req.actual_end_date:
            item.actual_end_date = req.actual_end_date
            item.status = 2  # 已完成

        # 计算偏差
        planned_days = item.planned_duration_days or 0
        if item.actual_start_date and item.planned_end_date:
            from math import ceil
            elapsed = (datetime.now().date() - item.actual_start_date).days if item.actual_start_date <= date.today() else 0
            expected_progress = (elapsed / planned_days * 100) if planned_days > 0 else 0
            variance = req.progress_percentage - expected_progress
            item.schedule_variance_days = ceil(variance / 100 * planned_days) if planned_days > 0 else 0

        db.commit()
        db.refresh(item)

        return {
            "code": 200, "message": "进度更新成功",
            "data": {
                "id": item_id, "old_progress": old_progress, "new_progress": req.progress_percentage,
                "schedule_variance_days": item.schedule_variance_days,
                "updated_at": datetime.now().isoformat()
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# ========== 专属功能：风险概览 ==========

@router.get("/{item_id}/risk-dashboard", response_model=dict)
def get_risk_dashboard(item_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """获取项目风险概览仪表盘"""
    try:
        item = db.query(DeliveryEnhanced).filter(DeliveryEnhanced.id == item_id).first()
        if not item:
            raise HTTPException(status_code=404, detail="不存在")
        _check_owner(item, current_user)

        data = item.to_dict()
        risks = []
        if data.get('risk_items'):
            try:
                risks = json.loads(data['risk_items']) if isinstance(data['risk_items'], str) else data['risk_items']
            except:
                pass

        issues = []
        if data.get('issues_list'):
            try:
                issues = json.loads(data['issues_list']) if isinstance(data['issues_list'], str) else data['issues_list']
            except:
                pass

        # 风险评级
        total_risk_score = sum(r.get('probability', 0) * r.get('impact', 0) for r in risks) if risks else 0
        risk_level = "low" if total_risk_score < 10 else ("medium" if total_risk_score < 25 else ("high" if total_risk_score < 50 else "critical"))

        open_issues = [i for i in issues if i.get('status') != 'resolved']

        return {
            "code": 200, "message": "success",
            "data": {
                "project_id": item_id,
                "delivery_no": data.get('delivery_no'),
                "current_phase": data.get('delivery_phase'),
                "progress": data.get('progress_percentage'),
                "overall_risk_level": risk_level,
                "total_risk_score": total_risk_score,
                "risk_items": risks,
                "open_issues_count": len(open_issues),
                "issues_summary": open_issues[:5],
                "complexity_rating": data.get('complexity_rating'),
                "recommendations": [
                    "重点关注高概率高影响的风险项" if total_risk_score >= 25 else "当前风险可控，持续监控"
                ]
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== 专属功能：添加里程碑 ==========

class MilestoneAddRequest(BaseModel):
    name: str = Field(..., description="里程碑名称")
    planned_date: date = Field(..., description="计划日期")
    description: Optional[str] = None
    deliverables: Optional[List[str]] = Field(None, description="关联交付物")


@router.post("/{item_id}/add-milestone", response_model=dict)
def add_milestone(item_id: int, req: MilestoneAddRequest, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    """添加项目里程碑"""
    try:
        item = db.query(DeliveryEnhanced).filter(DeliveryEnhanced.id == item_id).first()
        if not item:
            raise HTTPException(status_code=404, detail="不存在")
        _check_owner(item, current_user)

        existing = []
        if item.milestones:
            try:
                existing = json.loads(item.milestones) if isinstance(item.milestones, str) else item.milestones
            except:
                existing = []

        new_milestone = {
            "name": req.name,
            "planned_date": req.planned_date.strftime('%Y-%m-%d'),
            "actual_date": None,
            "status": "pending",
            "progress": 0,
            "description": req.description,
            "deliverables": req.deliverables or [],
            "created_at": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        existing.append(new_milestone)
        item.milestones = json.dumps(existing, ensure_ascii=False)

        # 更新完成率
        completed = sum(1 for m in existing if m.get('status') == 'completed')
        item.milestone_completion_rate = round(completed / len(existing), 2) if existing else 0

        db.commit()
        db.refresh(item)

        return {
            "code": 200, "message": "里程碑添加成功",
            "data": {
                "project_id": item_id,
                "added_milestone": new_milestone,
                "total_milestones": len(existing),
                "completion_rate": item.milestone_completion_rate
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
