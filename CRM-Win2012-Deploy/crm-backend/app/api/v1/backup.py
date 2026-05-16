from fastapi import APIRouter, Depends, HTTPException
from typing import Optional

from app.core.security import get_current_user, require_admin
from backup_tool import (
    backup_full,
    backup_single_tables,
    restore_backup,
    list_backups,
    delete_backup,
    auto_cleanup
)

router = APIRouter(prefix="/api/backup", tags=["数据备份"])


@router.post("/full", response_model=dict)
def create_full_backup(
    backup_name: Optional[str] = None,
    current_user: dict = Depends(require_admin)
):
    result = backup_full(backup_name)
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result["message"])
    return {"code": 200, "message": "备份成功", "data": result}


@router.get("/status", response_model=dict)
def get_backup_status(
    current_user: dict = Depends(require_admin)
):
    from backup_tool import get_backup_config, get_last_backup_time
    config = get_backup_config()
    last_backup = get_last_backup_time()
    return {
        "code": 200,
        "message": "success",
        "data": {
            "auto_backup_enabled": config.get("auto_backup", False),
            "backup_path": config.get("backup_path", "./backups"),
            "last_backup_time": last_backup,
            "max_backups": config.get("max_backups", 10)
        }
    }


@router.post("/quick", response_model=dict)
def create_quick_backup(
    tables: Optional[list[str]] = None,
    backup_name: Optional[str] = None,
    current_user: dict = Depends(require_admin)
):
    result = backup_single_tables(tables, backup_name)
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result["message"])
    return {"code": 200, "message": "快速备份成功", "data": result}


@router.get("/list", response_model=dict)
def get_backup_list(current_user: dict = Depends(require_admin)):
    result = list_backups()
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result["message"])
    return {"code": 200, "message": "success", "data": result}


@router.post("/restore", response_model=dict)
def restore_database(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="仅管理员可操作")
    backup_file = data.get("backup_file")
    if not backup_file:
        raise HTTPException(status_code=400, detail="请指定备份文件")
    result = restore_backup(backup_file, force=True)
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result["message"])
    return {"code": 200, "message": "恢复成功", "data": result}


@router.delete("/delete/{filename}", response_model=dict)
def delete_backup_file(
    filename: str,
    current_user: dict = Depends(require_admin)
):
    result = delete_backup(filename)
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result["message"])
    return {"code": 200, "message": "删除成功", "data": result}


@router.post("/cleanup", response_model=dict)
def cleanup_old_backups(
    data: Optional[dict] = None,
    current_user: dict = Depends(require_admin)
):
    keep_count = (data or {}).get("keep_count", 10)
    result = auto_cleanup(keep_count)
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result["message"])
    return {"code": 200, "message": "清理成功", "data": result}
