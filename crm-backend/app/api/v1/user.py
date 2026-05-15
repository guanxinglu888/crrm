"""
用户管理API
"""

from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.models import User
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/user", tags=["用户管理"])


class UserCreate(BaseModel):
    username: str
    password: str
    real_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    role: str = "sales"
    department: Optional[str] = None
    position: Optional[str] = None


class UserUpdate(BaseModel):
    real_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    role: Optional[str] = None
    department: Optional[str] = None
    position: Optional[str] = None
    status: Optional[int] = None


class PasswordChange(BaseModel):
    old_password: str
    new_password: str


@router.get("/list", summary="获取用户列表")
async def get_user_list(
    keyword: Optional[str] = Query(None, description="关键词搜索"),
    role: Optional[str] = Query(None, description="角色筛选"),
    department: Optional[str] = Query(None, description="部门筛选"),
    status: Optional[int] = Query(None, description="状态筛选"),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取用户列表"""
    if current_user["role"] not in ["admin", "sales_manager"]:
        raise HTTPException(status_code=403, detail="无权限访问")

    query = db.query(User)

    if keyword:
        query = query.filter(
            or_(
                User.username.contains(keyword),
                User.real_name.contains(keyword),
                User.phone.contains(keyword)
            )
        )

    if role:
        query = query.filter(User.role == role)

    if department:
        query = query.filter(User.department == department)

    if status is not None:
        query = query.filter(User.status == status)

    total = query.count()
    users = query.order_by(User.create_time.desc()).offset((page - 1) * size).limit(size).all()

    return {
        "code": 200,
        "message": "success",
        "data": {
            "items": [u.to_dict() for u in users],
            "total": total,
            "page": page,
            "size": size
        }
    }


@router.get("/profile", summary="获取当前用户信息")
async def get_profile(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取当前登录用户信息"""
    user = db.query(User).filter(User.id == current_user["id"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    user_data = user.to_dict()
    user_data["permissions"] = get_permissions_by_role(user.role)

    return {
        "code": 200,
        "message": "success",
        "data": user_data
    }


@router.put("/profile", summary="更新个人资料")
async def update_profile(
    profile_data: UserUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新个人资料"""
    user = db.query(User).filter(User.id == current_user["id"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    allowed_fields = ["real_name", "phone", "email", "avatar"]
    update_dict = profile_data.dict(exclude_unset=True)

    for key, value in update_dict.items():
        if key in allowed_fields:
            setattr(user, key, value)

    db.commit()
    db.refresh(user)

    return {
        "code": 200,
        "message": "资料更新成功",
        "data": user.to_dict()
    }


@router.get("/{user_id}", summary="获取用户详情")
async def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取用户详情"""
    if current_user["role"] not in ["admin", "sales_manager"] and current_user["id"] != user_id:
        raise HTTPException(status_code=403, detail="无权限访问")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    return {
        "code": 200,
        "message": "success",
        "data": user.to_dict()
    }


@router.post("/", summary="创建用户")
async def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_admin)
):
    """创建新用户"""
    existing = db.query(User).filter(User.username == user_data.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="用户名已存在")

    from app.core.security import get_password_hash

    user = User(
        username=user_data.username,
        password=get_password_hash(user_data.password),
        real_name=user_data.real_name,
        phone=user_data.phone,
        email=user_data.email,
        role=user_data.role,
        department=user_data.department,
        position=user_data.position,
        status=1
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    logger.info(f"用户 {current_user.get('username')} 创建了新用户: {user.username}")

    return {
        "code": 200,
        "message": "用户创建成功",
        "data": user.to_dict()
    }


@router.put("/{user_id}", summary="更新用户")
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_admin)
):
    """更新用户信息"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    update_dict = user_data.dict(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(user, key, value)

    db.commit()
    db.refresh(user)

    logger.info(f"用户 {current_user.get('username')} 更新了用户: {user.username}")

    return {
        "code": 200,
        "message": "用户信息更新成功",
        "data": user.to_dict()
    }


@router.put("/{user_id}/password", summary="修改密码")
async def change_password(
    user_id: int,
    password_data: PasswordChange,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """修改密码"""
    if current_user["role"] not in ["admin", "sales_manager"] and current_user["id"] != user_id:
        raise HTTPException(status_code=403, detail="无权限修改他人密码")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    from app.core.security import verify_password, get_password_hash

    if current_user["role"] != "admin" and current_user["role"] != "sales_manager":
        if not verify_password(password_data.old_password, user.password):
            raise HTTPException(status_code=400, detail="原密码错误")

    user.password = get_password_hash(password_data.new_password)
    db.commit()

    logger.info(f"用户 {current_user.get('username')} 修改了用户 {user.username} 的密码")

    return {
        "code": 200,
        "message": "密码修改成功"
    }


@router.put("/{user_id}/status", summary="启用/禁用用户")
async def toggle_user_status(
    user_id: int,
    status: int = Query(..., description="状态 0-禁用 1-启用"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_admin)
):
    """启用或禁用用户"""
    if current_user["id"] == user_id:
        raise HTTPException(status_code=400, detail="不能禁用自己")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    user.status = status
    db.commit()

    logger.info(f"用户 {current_user.get('username')} {'启用' if status else '禁用'}了用户: {user.username}")

    return {
        "code": 200,
        "message": f"用户已{'启用' if status else '禁用'}"
    }


@router.delete("/{user_id}", summary="删除用户")
async def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_admin)
):
    """删除用户"""
    if current_user["id"] == user_id:
        raise HTTPException(status_code=400, detail="不能删除自己")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    user.status = 0
    db.commit()

    logger.info(f"用户 {current_user.get('username')} 删除了用户: {user.username}")

    return {
        "code": 200,
        "message": "用户已删除"
    }


@router.get("/roles/all", summary="获取所有角色")
async def get_all_roles(
    current_user: dict = Depends(get_current_user)
):
    """获取所有角色列表"""
    roles = [
        {"value": "admin", "label": "管理员", "description": "系统管理员，拥有所有权限"},
        {"value": "sales_manager", "label": "销售主管", "description": "可管理销售团队，查看全部数据"},
        {"value": "sales", "label": "销售人员", "description": "只能查看和管理自己的客户"},
        {"value": "customer_service", "label": "客服", "description": "负责客户回访和售后"},
    ]

    return {
        "code": 200,
        "message": "success",
        "data": roles
    }


@router.get("/departments/all", summary="获取所有部门")
async def get_all_departments(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取所有部门列表"""
    departments = db.query(User.department).filter(
        User.department.isnot(None),
        User.department != ""
    ).distinct().all()

    return {
        "code": 200,
        "message": "success",
        "data": [d[0] for d in departments if d[0]]
    }


def get_permissions_by_role(role: str) -> dict:
    """根据角色获取权限"""
    base_permissions = {
        "view_own_data": True,
        "edit_own_data": True,
        "view_team_data": False,
        "edit_team_data": False,
        "view_all_data": False,
        "edit_all_data": False,
        "system_settings": False,
        "user_management": False,
        "role_management": False,
    }

    if role == "admin":
        return {k: True for k in base_permissions}

    elif role == "sales_manager":
        perms = base_permissions.copy()
        perms.update({
            "view_team_data": True,
            "edit_team_data": True,
            "view_all_data": True,
            "system_settings": True,
        })
        return perms

    elif role == "customer_service":
        perms = base_permissions.copy()
        perms.update({
            "view_team_data": True,
        })
        return perms

    return base_permissions
