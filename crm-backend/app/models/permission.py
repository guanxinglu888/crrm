from datetime import datetime
from sqlalchemy import Column, Integer, BigInteger, String, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from .base import BaseMixin
from app.core.database import Base


class Role(BaseMixin, Base):
    """角色表"""
    __tablename__ = "role"

    name = Column(String(50), unique=True, nullable=False, comment="角色名称")
    code = Column(String(50), unique=True, nullable=False, comment="角色编码")
    description = Column(Text, comment="角色描述")
    status = Column(Integer, default=1, comment="状态 0-禁用 1-启用")
    sort_order = Column(Integer, default=0, comment="排序")
    is_system = Column(Boolean, default=False, comment="是否系统内置角色")

    users = relationship("UserRole", back_populates="role")
    permissions = relationship("RolePermission", back_populates="role")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "code": self.code,
            "description": self.description,
            "status": self.status,
            "sort_order": self.sort_order,
            "is_system": self.is_system,
            "create_time": self.create_time.strftime("%Y-%m-%d %H:%M:%S") if self.create_time else None,
            "update_time": self.update_time.strftime("%Y-%m-%d %H:%M:%S") if self.update_time else None
        }


class Permission(BaseMixin, Base):
    """权限表"""
    __tablename__ = "permission"

    name = Column(String(100), nullable=False, comment="权限名称")
    code = Column(String(100), unique=True, nullable=False, comment="权限编码")
    module = Column(String(50), comment="所属模块 customer/lead/opportunity/contract等")
    type = Column(String(20), default="menu", comment="类型 menu/button/api")
    parent_id = Column(Integer, default=0, comment="父级权限ID")
    path = Column(String(200), comment="前端路由路径")
    icon = Column(String(50), comment="图标")
    component = Column(String(200), comment="组件路径")
    description = Column(Text, comment="权限描述")
    sort_order = Column(Integer, default=0, comment="排序")
    status = Column(Integer, default=1, comment="状态 0-禁用 1-启用")

    roles = relationship("RolePermission", back_populates="permission")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "code": self.code,
            "module": self.module,
            "type": self.type,
            "parent_id": self.parent_id,
            "path": self.path,
            "icon": self.icon,
            "component": self.component,
            "description": self.description,
            "sort_order": self.sort_order,
            "status": self.status,
            "create_time": self.create_time.strftime("%Y-%m-%d %H:%M:%S") if self.create_time else None
        }


class RolePermission(Base):
    """角色权限关联表"""
    __tablename__ = "role_permission"

    id = Column(Integer, primary_key=True, autoincrement=True)
    role_id = Column(Integer, ForeignKey("role.id"), nullable=False, comment="角色ID")
    permission_id = Column(Integer, ForeignKey("permission.id"), nullable=False, comment="权限ID")
    create_time = Column(DateTime, default=datetime.now, comment="创建时间")

    role = relationship("Role", back_populates="permissions")
    permission = relationship("Permission", back_populates="roles")


class UserRole(Base):
    """用户角色关联表"""
    __tablename__ = "user_role"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("user.id"), nullable=False, comment="用户ID")
    role_id = Column(Integer, ForeignKey("role.id"), nullable=False, comment="角色ID")
    create_time = Column(DateTime, default=datetime.now, comment="创建时间")
    created_by = Column(BigInteger, comment="创建人")

    role = relationship("Role", back_populates="users")
