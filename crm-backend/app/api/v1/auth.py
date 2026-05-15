from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from app.core.database import get_db
from app.core.security import (
    create_access_token,
    get_password_hash,
    get_current_user,
    decode_access_token,
)
from app.crud.user import authenticate_user
from app.models import User
from app.schemas import LoginRequest, RegisterRequest

router = APIRouter(prefix="/api/auth", tags=["认证"])


class RefreshTokenRequest(BaseModel):
    token: str


@router.post("/register", response_model=dict)
def register(request: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.username == request.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="用户名已存在")
    user = User(
        username=request.username,
        password=get_password_hash(request.password),
        real_name=request.real_name or "",
        role="sales",
        email=request.email or "",
        phone=request.phone or ""
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "code": 200,
        "message": "注册成功",
        "data": {
            "id": user.id,
            "username": user.username,
            "real_name": user.real_name,
            "role": user.role
        }
    }


@router.post("/login", response_model=dict)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    """用户登录"""
    user = authenticate_user(db, request.username, request.password)
    if not user:
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    access_token = create_access_token(
        data={"sub": str(user.id), "username": user.username, "role": user.role}
    )
    
    # 返回用户基本信息（包含role用于前端权限控制）
    return {
        "code": 200,
        "message": "登录成功",
        "data": {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "username": user.username,
                "real_name": user.real_name,
                "role": user.role,
                "email": user.email or "",
                "phone": user.phone or "",
                "department": user.department or ""
            }
        }
    }


@router.get("/users", response_model=dict)
def get_users(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取用户列表（审批人选择等）"""
    users = db.query(User).filter(User.status == 1).all()
    return {
        "code": 200,
        "message": "success",
        "data": [{"id": u.id, "username": u.username, "real_name": u.real_name, "role": u.role} for u in users]
    }


@router.post("/refresh", response_model=dict)
def refresh_token(
    request: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    """刷新访问令牌"""
    try:
        payload = decode_access_token(request.token)

        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(status_code=401, detail="无效的令牌：缺少用户标识")

        user = db.query(User).filter(User.id == int(user_id)).first()
        if not user:
            raise HTTPException(status_code=401, detail="用户不存在")

        if user.status != 1:
            raise HTTPException(status_code=403, detail="用户已被禁用，无法刷新令牌")

        new_access_token = create_access_token(
            data={
                "sub": str(user.id),
                "username": user.username,
                "role": user.role
            }
        )

        from datetime import timedelta
        expires_in = 3600

        return {
            "code": 200,
            "message": "令牌刷新成功",
            "data": {
                "access_token": new_access_token,
                "token_type": "bearer",
                "expires_in": expires_in,
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "real_name": user.real_name,
                    "role": user.role
                }
            }
        }

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=401, detail="令牌刷新失败，请重新登录")


@router.get("/me", response_model=dict)
def get_current_user_info(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取当前登录用户信息"""
    user = db.query(User).filter(User.id == current_user["id"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "id": user.id,
            "username": user.username,
            "real_name": user.real_name,
            "role": user.role,
            "email": user.email or "",
            "phone": user.phone or "",
            "department": user.department or "",
            "avatar": user.avatar or ""
        }
    }


@router.post("/verify", response_model=dict)
def verify_token(
    request: RefreshTokenRequest
):
    """验证令牌有效性"""
    try:
        payload = decode_access_token(request.token)

        return {
            "code": 200,
            "message": "令牌有效",
            "data": {
                "valid": True,
                "user_id": payload.get("sub"),
                "username": payload.get("username"),
                "role": payload.get("role"),
                "exp": payload.get("exp")
            }
        }

    except HTTPException as e:
        return {
            "code": 401,
            "message": "令牌无效或已过期",
            "data": {
                "valid": False,
                "error": e.detail
            }
        }
