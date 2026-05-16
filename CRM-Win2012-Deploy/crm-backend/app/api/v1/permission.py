from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.permission import Role, Permission, RolePermission, UserRole
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/permission", tags=["权限管理"])


class RoleCreate(BaseModel):
    name: str
    code: str
    description: Optional[str] = ""
    status: int = 1


class RoleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[int] = None


class PermissionCreate(BaseModel):
    name: str
    code: str
    module: Optional[str] = ""
    type: str = "menu"
    parent_id: int = 0
    path: Optional[str] = ""
    icon: Optional[str] = ""
    component: Optional[str] = ""
    description: Optional[str] = ""


class AssignPermission(BaseModel):
    permission_ids: List[int]


class AssignRole(BaseModel):
    role_ids: List[int]


@router.get("/roles", response_model=dict)
def get_role_list(
    keyword: Optional[str] = None,
    status: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取角色列表"""
    query = db.query(Role)
    
    if keyword:
        query = query.filter(Role.name.contains(keyword) | Role.code.contains(keyword))
    if status is not None:
        query = query.filter(Role.status == status)
    
    items = query.order_by(Role.sort_order, Role.id).all()
    return {
        "code": 200,
        "message": "success",
        "data": [item.to_dict() for item in items]
    }


@router.post("/roles", response_model=dict)
def create_role(
    role_data: RoleCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """创建角色"""
    existing = db.query(Role).filter(Role.code == role_data.code).first()
    if existing:
        raise HTTPException(status_code=400, detail="角色编码已存在")
    
    role = Role(
        name=role_data.name,
        code=role_data.code,
        description=role_data.description,
        status=role_data.status
    )
    db.add(role)
    db.commit()
    db.refresh(role)
    
    logger.info(f"用户{current_user['username']}创建角色: {role.name}")
    return {"code": 200, "message": "创建成功", "data": role.to_dict()}


@router.put("/roles/{role_id}", response_model=dict)
def update_role(
    role_id: int,
    role_data: RoleUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """更新角色"""
    role = db.query(Role).filter(Role.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="角色不存在")
    
    if role.is_system:
        raise HTTPException(status_code=403, detail="系统内置角色不允许修改")
    
    if role_data.name is not None:
        role.name = role_data.name
    if role_data.description is not None:
        role.description = role_data.description
    if role_data.status is not None:
        role.status = role_data.status
    
    db.commit()
    logger.info(f"用户{current_user['username']}更新角色: {role.name}")
    return {"code": 200, "message": "更新成功", "data": role.to_dict()}


@router.delete("/roles/{role_id}", response_model=dict)
def delete_role(
    role_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """删除角色"""
    role = db.query(Role).filter(Role.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="角色不存在")
    
    if role.is_system:
        raise HTTPException(status_code=403, detail="系统内置角色不允许删除")
    
    user_count = db.query(UserRole).filter(UserRole.role_id == role_id).count()
    if user_count > 0:
        raise HTTPException(status_code=400, detail=f"该角色已分配给{user_count}个用户，请先解除关联")
    
    db.query(RolePermission).filter(RolePermission.role_id == role_id).delete()
    db.delete(role)
    db.commit()
    
    logger.info(f"用户{current_user['username']}删除角色ID: {role_id}")
    return {"code": 200, "message": "删除成功"}


@router.get("/permissions", response_model=dict)
def get_permission_list(
    module: Optional[str] = None,
    type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取权限列表（树形结构）"""
    query = db.query(Permission)
    
    if module:
        query = query.filter(Permission.module == module)
    if type:
        query = query.filter(Permission.type == type)
    
    items = query.order_by(Permission.sort_order, Permission.id).all()
    
    def build_tree(items, parent_id=0):
        result = []
        for item in items:
            if item.parent_id == parent_id:
                node = item.to_dict()
                node["children"] = build_tree(items, item.id)
                result.append(node)
        return result
    
    return {
        "code": 200,
        "message": "success",
        "data": build_tree(items)
    }


@router.post("/permissions", response_model=dict)
def create_permission(
    perm_data: PermissionCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """创建权限"""
    existing = db.query(Permission).filter(Permission.code == perm_data.code).first()
    if existing:
        raise HTTPException(status_code=400, detail="权限编码已存在")
    
    perm = Permission(
        name=perm_data.name,
        code=perm_data.code,
        module=perm_data.module,
        type=perm_data.type,
        parent_id=perm_data.parent_id,
        path=perm_data.path,
        icon=perm_data.icon,
        component=perm_data.component,
        description=perm_data.description
    )
    db.add(perm)
    db.commit()
    db.refresh(perm)
    
    logger.info(f"用户{current_user['username']}创建权限: {perm.name}")
    return {"code": 200, "message": "创建成功", "data": perm.to_dict()}


@router.get("/roles/{role_id}/permissions", response_model=dict)
def get_role_permissions(
    role_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取角色的权限列表"""
    items = db.query(RolePermission).filter(RolePermission.role_id == role_id).all()
    permission_ids = [item.permission_id for item in items]
    
    return {
        "code": 200,
        "message": "success",
        "data": permission_ids
    }


@router.post("/roles/{role_id}/permissions", response_model=dict)
def assign_permissions_to_role(
    role_id: int,
    data: AssignPermission,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """为角色分配权限"""
    role = db.query(Role).filter(Role.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="角色不存在")
    
    db.query(RolePermission).filter(RolePermission.role_id == role_id).delete()
    
    for perm_id in data.permission_ids:
        rp = RolePermission(role_id=role_id, permission_id=perm_id)
        db.add(rp)
    
    db.commit()
    logger.info(f"用户{current_user['username']}为角色{role.name}分配了{len(data.permission_ids)}个权限")
    return {"code": 200, "message": f"已分配{len(data.permission_ids)}个权限"}


@router.get("/users/{user_id}/roles", response_model=dict)
def get_user_roles(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取用户的角色列表"""
    items = db.query(UserRole).filter(UserRole.user_id == user_id).all()
    roles = []
    for item in items:
        if item.role:
            roles.append(item.role.to_dict())
    
    return {
        "code": 200,
        "message": "success",
        "data": roles
    }


@router.post("/users/{user_id}/roles", response_model=dict)
def assign_roles_to_user(
    user_id: int,
    data: AssignRole,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """为用户分配角色"""
    from app.models import User
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    db.query(UserRole).filter(UserRole.user_id == user_id).delete()
    
    for role_id in data.role_ids:
        ur = UserRole(user_id=user_id, role_id=role_id, created_by=current_user["id"])
        db.add(ur)
    
    db.commit()
    logger.info(f"用户{current_user['username']}为用户{user.username}分配了{len(data.role_ids)}个角色")
    return {"code": 200, "message": f"已分配{len(data.role_ids)}个角色"}


@router.get("/my-permissions", response_model=dict)
def get_my_permissions(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取当前用户的权限列表（用于前端路由控制）"""
    user_roles = db.query(UserRole).filter(UserRole.user_id == current_user["id"]).all()
    role_ids = [ur.role_id for ur in user_roles]
    
    if not role_ids:
        return {"code": 200, "message": "success", "data": []}
    
    role_perms = db.query(RolePermission).filter(RolePermission.role_id.in_(role_ids)).all()
    perm_ids = list(set([rp.permission_id for rp in role_perms]))
    
    permissions = db.query(Permission).filter(Permission.id.in_(perm_ids)).all()
    
    return {
        "code": 200,
        "message": "success",
        "data": [p.to_dict() for p in permissions]
    }


@router.post("/init-default-data", response_model=dict)
def init_default_permission_data(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """初始化默认的权限和角色数据（仅执行一次）"""
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="仅管理员可执行此操作")
    
    created_roles = 0
    created_perms = 0
    
    default_roles = [
        {"name": "超级管理员", "code": "admin", "description": "系统超级管理员，拥有所有权限", "is_system": True},
        {"name": "团队主管", "code": "sales_manager", "description": "销售团队主管，可管理团队数据和报表", "is_system": True},
        {"name": "销售人员", "code": "sales", "description": "销售人员，管理自己的客户和商机", "is_system": True},
        {"name": "实施人员", "code": "implementer", "description": "项目实施人员，负责合同交付和任务管理", "is_system": True},
        {"name": "服务人员", "code": "customer_service", "description": "客户服务人员，负责回访和售后服务", "is_system": True},
        {"name": "只读用户", "code": "readonly", "description": "只读用户，只能查看数据", "is_system": True},
    ]
    
    for role_data in default_roles:
        existing = db.query(Role).filter(Role.code == role_data["code"]).first()
        if not existing:
            role = Role(
                name=role_data["name"],
                code=role_data["code"],
                description=role_data["description"],
                is_system=role_data["is_system"]
            )
            db.add(role)
            created_roles += 1
    
    default_permissions = [
        # 客户管理模块
        {"name": "客户管理", "code": "customer:view", "module": "customer", "type": "menu", "path": "/customer", "icon": "User"},
        {"name": "新建客户", "code": "customer:create", "module": "customer", "type": "button"},
        {"name": "编辑客户", "code": "customer:edit", "module": "customer", "type": "button"},
        {"name": "删除客户", "code": "customer:delete", "module": "customer", "type": "button"},
        {"name": "导入导出", "code": "customer:import", "module": "customer", "type": "button"},
        {"name": "公海客户", "code": "sea_customer:view", "module": "customer", "type": "menu", "path": "/sea-customer"},
        
        # 线索管理模块
        {"name": "线索管理", "code": "lead:view", "module": "lead", "type": "menu", "path": "/lead", "icon": "Opportunity"},
        {"name": "新建线索", "code": "lead:create", "module": "lead", "type": "button"},
        
        # 商机管理模块
        {"name": "商机管理", "code": "opportunity:view", "module": "opportunity", "type": "menu", "path": "/opportunity", "icon": "TrendCharts"},
        {"name": "新建商机", "code": "opportunity:create", "module": "opportunity", "type": "button"},
        {"name": "商机看板", "code": "opportunity:kanban", "module": "opportunity", "type": "menu", "path": "/opportunity-kanban"},
        
        # 合同管理模块
        {"name": "合同管理", "code": "contract:view", "module": "contract", "type": "menu", "path": "/contract", "icon": "Document"},
        {"name": "新建合同", "code": "contract:create", "module": "contract", "type": "button"},
        
        # 报价管理模块
        {"name": "报价管理", "code": "quotation:view", "module": "quotation", "type": "menu", "path": "/quotation"},
        
        # 交付管理模块
        {"name": "交付管理", "code": "delivery:view", "module": "delivery", "type": "menu", "path": "/delivery"},
        
        # 任务管理模块
        {"name": "任务管理", "code": "task:view", "module": "task", "type": "menu", "path": "/task"},
        
        # 回访管理模块
        {"name": "回访管理", "code": "followup:view", "module": "followup", "type": "menu", "path": "/followup"},
        
        # 续费管理模块
        {"name": "续费管理", "code": "renewal:view", "module": "renewal", "type": "menu", "path": "/renewal"},
        
        # 工单管理模块
        {"name": "工单管理", "code": "ticket:view", "module": "ticket", "type": "menu", "path": "/ticket", "icon": "Ticket"},
        {"name": "处理工单", "code": "ticket:handle", "module": "ticket", "type": "button"},
        
        # 系统管理模块
        {"name": "Dashboard", "code": "dashboard:view", "module": "system", "type": "menu", "path": "/dashboard", "icon": "DataAnalysis"},
        {"name": "用户管理", "code": "user:view", "module": "system", "type": "menu", "path": "/system/users"},
        {"name": "角色管理", "code": "role:view", "module": "system", "type": "menu", "path": "/system/roles"},
        {"name": "权限管理", "code": "permission:view", "module": "system", "type": "menu", "path": "/system/permissions"},
        {"name": "目标管理", "code": "target:view", "module": "system", "type": "menu", "path": "/system/targets"},
        {"name": "报表中心", "code": "report:view", "module": "system", "type": "menu", "path": "/report"},
        {"name": "Excel导入", "code": "excel:view", "module": "system", "type": "menu", "path": "/excel-import"},
    ]
    
    for perm_data in default_permissions:
        existing = db.query(Permission).filter(Permission.code == perm_data["code"]).first()
        if not existing:
            perm = Permission(**perm_data)
            db.add(perm)
            created_perms += 1
    
    db.commit()
    
    logger.info(f"初始化默认数据: 创建{created_roles}个角色, {created_perms}个权限")
    return {
        "code": 200,
        "message": f"初始化完成：创建{created_roles}个角色，{created_perms}个权限",
        "data": {"created_roles": created_roles, "created_perms": created_perms}
    }
