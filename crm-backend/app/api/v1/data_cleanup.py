"""
数据清理API路由
提供数据清理、预览、历史查询等功能
"""

from fastapi import APIRouter, Depends, HTTPException
from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime

from app.core.security import get_current_user, require_admin
from app.services.data_cleanup_service import (
    backup_full,
    backup_single_tables,
    list_backups,
    delete_backup,
    restore_backup,
    auto_cleanup,
    get_backup_config,
    get_last_backup_time,
    get_all_tables,
    preview_cleanup,
    execute_cleanup,
    get_cleanup_history
)

router = APIRouter(prefix="/api/data-cleanup", tags=["数据清理"])


# ==================== 数据模型 ====================

class CleanupRequest(BaseModel):
    """清理请求模型"""
    tables: List[str]  # 要清理的表列表
    days: Optional[int] = None  # 清理N天前的数据（None表示全部）
    auto_backup: bool = True  # 是否自动备份


class PreviewRequest(BaseModel):
    """预览请求模型"""
    tables: List[str]
    days: Optional[int] = None


# ==================== 备份相关接口 ====================

@router.post("/backup/full")
def create_full_backup(
    backup_name: Optional[str] = None,
    current_user: dict = Depends(require_admin)
):
    """创建完整数据库备份"""
    result = backup_full(backup_name)
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result.get("message", "备份失败"))
    return {"code": 200, "message": "备份成功", "data": result}


@router.post("/backup/tables")
def create_table_backup(
    tables: Optional[List[str]] = None,
    backup_name: Optional[str] = None,
    current_user: dict = Depends(require_admin)
):
    """备份指定的表"""
    result = backup_single_tables(tables, backup_name)
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result.get("message", "备份失败"))
    return {"code": 200, "message": "表备份成功", "data": result}


@router.get("/backup/list")
def get_backup_list(current_user: dict = Depends(require_admin)):
    """获取备份文件列表"""
    result = list_backups()
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result.get("message", "获取列表失败"))
    return {"code": 200, "message": "success", "data": result}


@router.delete("/backup/{filename}")
def delete_backup_file(
    filename: str,
    current_user: dict = Depends(require_admin)
):
    """删除备份文件"""
    # 安全检查：防止路径遍历攻击
    if ".." in filename or "/" in filename or "\\" in filename:
        raise HTTPException(status_code=400, detail="非法的文件名")
    
    result = delete_backup(filename)
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result.get("message", "删除失败"))
    return {"code": 200, "message": "删除成功", "data": result}


@router.post("/backup/restore")
def restore_database(
    data: dict,
    current_user: dict = Depends(require_admin)
):
    """从备份恢复数据库"""
    backup_file = data.get("backup_file")
    if not backup_file:
        raise HTTPException(status_code=400, detail="请指定备份文件")
    
    result = restore_backup(backup_file, force=True)
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result.get("message", "恢复失败"))
    return {"code": 200, "message": "恢复成功，建议重启服务", "data": result}


@router.post("/backup/auto-cleanup")
def cleanup_old_backups(
    keep_count: int = 10,
    current_user: dict = Depends(require_admin)
):
    """自动清理旧备份文件"""
    result = auto_cleanup(keep_count)
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result.get("message", "清理失败"))
    return {"code": 200, "message": "自动清理完成", "data": result}


@router.get("/backup/status")
def get_backup_status(current_user: dict = Depends(require_admin)):
    """获取备份状态信息"""
    config = get_backup_config()
    last_backup = get_last_backup_time()
    
    # 获取备份列表统计
    list_result = list_backups()
    backup_count = len(list_result.get("backups", []))
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            **config,
            "last_backup_time": last_backup,
            "total_backups": backup_count
        }
    }


# ==================== 数据清理核心接口 ====================

@router.get("/tables")
def get_cleanable_tables(
    current_user: dict = Depends(require_admin)
):
    """
    获取所有可清理的业务表
    返回表名、行数、列数等信息
    """
    try:
        tables = get_all_tables()
        
        # 按业务模块分组
        grouped_tables = group_tables_by_module(tables)
        
        return {
            "code": 200,
            "message": "success",
            "data": {
                "all_tables": tables,
                "grouped_tables": grouped_tables,
                "total_tables": len(tables),
                "total_rows": sum(t['row_count'] for t in tables if t['row_count'] > 0)
            }
        }
        
    except Exception:
        raise HTTPException(status_code=500, detail="获取表列表失败，请稍后重试或联系管理员")


@router.post("/preview")
def preview_data_cleanup(
    request: PreviewRequest,
    current_user: dict = Depends(require_admin)
):
    """
    预览将要清理的数据量
    在实际执行前调用，让用户确认影响范围
    """
    if not request.tables:
        raise HTTPException(status_code=400, detail="请选择要清理的表")
    
    conditions = {}
    if request.days:
        conditions['days'] = request.days
    
    result = preview_cleanup(request.tables, conditions)
    
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result.get("message", "预览失败"))
    
    return {
        "code": 200,
        "message": "预览成功",
        "data": result
    }


@router.post("/execute")
def execute_data_cleanup(
    request: CleanupRequest,
    current_user: dict = Depends(require_admin)
):
    """
    执行数据清理操作
    ⚠️ 危险操作：会永久删除数据！
    
    流程：
    1. 如果auto_backup=True，先创建完整备份
    2. 按条件删除指定表的数据
    3. 记录操作日志
    """
    if not request.tables:
        raise HTTPException(status_code=400, detail="请选择要清理的表")
    
    # 构建条件
    conditions = {}
    if request.days:
        conditions['days'] = request.days
    
    # 执行清理
    operator_id = current_user.get('id')
    result = execute_cleanup(
        tables=request.tables,
        conditions=conditions,
        backup_before=request.auto_backup,
        operator_id=operator_id
    )
    
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result.get("message", "清理失败"))
    
    return {
        "code": 200,
        "message": result.get("message", "清理成功"),
        "data": result
    }


@router.get("/history")
def get_cleanup_history_api(
    limit: int = 20,
    current_user: dict = Depends(require_admin)
):
    """获取数据清理操作历史"""
    result = get_cleanup_history(limit)
    
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result.get("message", "获取历史失败"))
    
    return {
        "code": 200,
        "message": "success",
        "data": result
    }


# ==================== 辅助函数 ====================

def group_tables_by_module(tables: List[dict]) -> dict:
    """
    将表按业务模块分组
    方便前端展示和选择
    """
    modules = {
        "客户管理": [],
        "线索商机": [],
        "合同报价": [],
        "回访续费": [],
        "产品库存": [],
        "任务工单": [],
        "系统管理": [],
        "其他": []
    }
    
    table_mapping = {
        # 客户管理
        'customer': '客户管理',
        'customer_field_config': '客户管理',
        'sea_customer': '客户管理',
        'customer_lifecycle': '客户管理',
        
        # 线索商机
        'lead': '线索商机',
        'opportunity': '线索商机',
        'lead_enhanced': '线索商机',
        'opportunity_enhanced': '线索商机',
        
        # 合同报价
        'contract': '合同报价',
        'quotation': '合同报价',
        'delivery': '合同报价',
        'contract_enhanced': '合同报价',
        'quotation_enhanced': '合同报价',
        'delivery_enhanced': '合同报价',
        
        # 回访续费
        'follow_up': '回访续费',
        'follow_up_enhanced': '回访续费',
        'renewal': '回访续费',
        'renewal_enhanced': '回访续费',
        
        # 产品库存
        'product': '产品库存',
        'product_category': '产品库存',
        'inventory': '产品库存',
        
        # 任务工单
        'task': '任务工单',
        'ticket': '任务工单',
        'schedule': '任务工单',
        
        # 系统管理
        'user': '系统管理',
        'operation_log': '系统管理',
        'system_log': '系统管理',
        'system_config': '系统管理',
        'approval': '系统管理',
        'knowledge': '系统管理',
        'notification': '系统管理',
        'report_config': '系统管理',
        'sales_target': '系统管理',
        'competitor': '系统管理',
        'workflow_config': '系统管理'
    }
    
    for table in tables:
        table_name = table['table_name']
        module = '其他'
        
        # 查找匹配的模块
        for key, mod in table_mapping.items():
            if key in table_name.lower():
                module = mod
                break
        
        modules[module].append(table)
    
    # 移除空模块
    return {k: v for k, v in modules.items() if v}
