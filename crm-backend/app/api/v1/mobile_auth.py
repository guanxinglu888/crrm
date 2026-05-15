"""
移动端认证API模块
提供移动端专用的登录、注册、Token刷新等接口
"""
from fastapi import APIRouter, HTTPException, Depends, Body
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import Optional

from app.core.security import create_access_token, create_refresh_token, verify_password, get_password_hash, get_current_user
from app.core.database import get_db
from app.models import User

router = APIRouter(prefix="/mobile/auth", tags=["mobile-auth"])


@router.post("/login", response_model=dict)
def mobile_login(
    data: dict = Body(...),
    db: Session = Depends(get_db)
):
    """
    移动端登录接口
    - 支持用户名或手机号登录
    - 同时注册推送设备Token
    - 返回长期有效的JWT Token（7天）
    """
    username = data.get("username")
    password = data.get("password")
    device_token = data.get("device_token")  # FCM Token
    platform = data.get("platform", "android")  # ios/android
    device_id = data.get("device_id", "")
    
    if not username or not password:
        raise HTTPException(status_code=400, detail="用户名和密码不能为空")
    
    # 查询用户（支持用户名或手机号）
    user = db.query(User).filter(
        (User.username == username) | (User.phone == username)
    ).first()
    
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    
    if user.status != "active":
        raise HTTPException(status_code=403, detail="账号已被禁用，请联系管理员")
    
    # 生成Token（有效期7天，比Web端更长）
    access_token = create_access_token(
        data={"sub": str(user.id), "role": user.role},
        expires_delta=timedelta(days=7)
    )
    refresh_token = create_refresh_token(user.id)
    
    # 注册推送设备（如果有提供device_token）
    if device_token:
        from app.services.push_service import register_device
        try:
            register_device(
                db=db,
                user_id=user.id,
                platform=platform,
                token=device_token,
                device_id=device_id
            )
            db.commit()
        except Exception as e:
            print(f"[Mobile Auth] 注册设备失败: {e}")
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "token": access_token,
            "refresh_token": refresh_token,
            "user": {
                "id": user.id,
                "username": user.username,
                "name": user.name,
                "role": user.role,
                "avatar_url": getattr(user, 'avatar_url', None),
                "phone": user.phone,
                "department": getattr(user, 'department', None),
            },
            "expires_in": 604800  # 7天的秒数
        }
    }


@router.post("/register", response_model=dict)
def mobile_register(
    data: dict = Body(...),
    db: Session = Depends(get_db)
):
    """移动端注册接口"""
    username = data.get("username")
    password = data.get("password")
    name = data.get("name")
    phone = data.get("phone")
    
    # 验证必填字段
    if not all([username, password, name, phone]):
        raise HTTPException(status_code=400, detail="请填写完整信息")
    
    # 检查用户名是否已存在
    existing_user = db.query(User).filter(User.username == username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="用户名已存在")
    
    # 检查手机号是否已存在
    existing_phone = db.query(User).filter(User.phone == phone).first()
    if existing_phone:
        raise HTTPException(status_code=400, detail="手机号已注册")
    
    # 创建用户
    hashed_password = get_password_hash(password)
    new_user = User(
        username=username,
        name=name,
        phone=phone,
        hashed_password=hashed_password,
        role="sales",
        status="active"
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # 自动登录并返回Token
    access_token = create_access_token(
        data={"sub": str(new_user.id), "role": new_user.role},
        expires_delta=timedelta(days=7)
    )
    refresh_token = create_refresh_token(new_user.id)
    
    return {
        "code": 200,
        "message": "注册成功",
        "data": {
            "token": access_token,
            "refresh_token": refresh_token,
            "user": {
                "id": new_user.id,
                "username": new_user.username,
                "name": new_user.name,
                "role": new_user.role,
                "phone": new_user.phone,
            }
        }
    }


@router.post("/refresh-token", response_model=dict)
def refresh_token_endpoint(
    data: dict = Body(...),
    db: Session = Depends(get_db)
):
    """刷新访问令牌"""
    refresh_token = data.get("refresh_token")
    device_id = data.get("device_id", "")
    
    if not refresh_token:
        raise HTTPException(status_code=400, detail="缺少refresh_token")
    
    # 验证refresh_token并获取用户ID
    from jose import JWTError, jwt
    from app.core.config import settings
    
    try:
        payload = jwt.decode(refresh_token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id = payload.get("sub")
        if payload.get("type") != "refresh":
            raise ValueError("Invalid token type")
    except (JWTError, ValueError) as e:
        raise HTTPException(status_code=401, detail="无效的refresh_token")
    
    # 查询用户
    user = db.query(User).filter(User.id == int(user_id)).first()
    if not user or user.status != "active":
        raise HTTPException(status_code=401, detail="用户不存在或已禁用")
    
    # 生成新的Token对
    new_access_token = create_access_token(
        data={"sub": str(user.id), "role": user.role},
        expires_delta=timedelta(days=7)
    )
    new_refresh_token = create_refresh_token(user.id)
    
    # 更新设备的最后活跃时间
    if device_id:
        from app.models.push_token import PushToken
        push_token_record = db.query(PushToken).filter(
            PushToken.device_id == device_id
        ).first()
        if push_token_record:
            from datetime import datetime
            push_token_record.last_active_time = datetime.now()
            db.commit()
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "token": new_access_token,
            "expires_in": 604800
        }
    }


@router.post("/logout", response_model=dict)
def mobile_logout(
    data: dict = Body(default={}),
    db: Session = Depends(get_db)
):
    """移动端登出（失效设备Token）"""
    device_id = data.get("device_id", "")
    
    if device_id:
        from app.models.push_token import PushToken
        push_token_record = db.query(PushToken).filter(
            PushToken.device_id == device_id
        ).first()
        if push_token_record:
            push_token_record.is_active = False
            db.commit()
    
    return {"code": 200, "message": "登出成功"}


@router.get("/me", response_model=dict)
def get_current_user_info(
    current_user: User = Depends(get_current_user),
):
    """获取当前登录用户的详细信息"""
    return {
        "code": 200,
        "message": "success",
        "data": {
            "id": current_user.id,
            "username": current_user.username,
            "name": current_user.name,
            "role": current_user.role,
            "phone": current_user.phone,
            "email": getattr(current_user, 'email', None),
            "department": getattr(current_user, 'department', None),
            "avatar_url": getattr(current_user, 'avatar_url', None),
            "permissions": get_user_permissions(current_user.role),
            "created_at": current_user.created_at.isoformat() if current_user.created_at else None,
        }
    }


def get_user_permissions(role: str) -> list:
    """根据角色返回权限列表"""
    permission_map = {
        "admin": ["customer:*", "opportunity:*", "contract:*", "system:*"],
        "manager": ["customer:read", "customer:write", "opportunity:*", "contract:*"],
        "sales": ["customer:read", "customer:write", "opportunity:read", "opportunity:write"],
        "service": ["customer:read", "followup:read", "followup:write", "delivery:*"],
    }
    return permission_map.get(role, [])
