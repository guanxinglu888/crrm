"""
数据清理与备份服务模块
实现完整的数据库备份和数据清理功能
"""

import os
import subprocess
import json
from datetime import datetime
from typing import Optional, Dict, List, Any
from sqlalchemy import text, inspect
from app.core.database import SessionLocal
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# 备份配置
BACKUP_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "backups")
CLEANUP_HISTORY_FILE = os.path.join(BACKUP_DIR, "cleanup_history.json")


def ensure_backup_dir():
    """确保备份目录存在"""
    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR)
        logger.info(f"创建备份目录: {BACKUP_DIR}")


def get_db_connection_params() -> Dict[str, str]:
    """获取数据库连接参数"""
    db_url = settings.DATABASE_URL
    if "mysql+pymysql" in db_url:
        # 解析 mysql+pymysql://user:pass@host:port/dbname
        db_url = db_url.replace("mysql+pymysql://", "mysql://")
    
    if "@" in db_url:
        auth_part, rest = db_url.split("@", 1)
        user_pass = auth_part.replace("mysql://", "")
        if ":" in user_pass:
            user, password = user_pass.split(":", 1)
        else:
            user = user_pass
            password = ""
        
        if "/" in rest:
            host_port, dbname = rest.rsplit("/", 1)
            if ":" in host_port:
                host, port = host_port.split(":")
            else:
                host = host_port
                port = "3306"
            
            return {
                "host": host,
                "port": port,
                "user": user,
                "password": password,
                "database": dbname.split("?")[0]  # 移除查询参数
            }
    
    raise ValueError("无法解析数据库连接字符串")


def backup_full(backup_name: Optional[str] = None) -> Dict[str, Any]:
    """
    创建完整数据库备份
    使用 mysqldump 命令进行备份
    """
    try:
        ensure_backup_dir()
        
        # 生成备份文件名
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_filename = backup_name or f"full_backup_{timestamp}"
        backup_file = os.path.join(BACKUP_DIR, f"{backup_filename}.sql")
        
        # 获取数据库连接参数
        db_params = get_db_connection_params()
        
        # 构建 mysqldump 命令
        cmd = [
            "mysqldump",
            f"--host={db_params['host']}",
            f"--port={db_params['port']}",
            f"--user={db_params['user']}",
            f"--password={db_params['password']}",
            "--single-transaction",
            "--routines",
            "--triggers",
            "--events",
            "--set-gtid-purged=OFF",
            db_params["database"]
        ]
        
        # 执行备份命令
        logger.info(f"开始完整数据库备份: {backup_file}")
        
        with open(backup_file, 'w', encoding='utf-8') as f:
            result = subprocess.run(
                cmd,
                stdout=f,
                stderr=subprocess.PIPE,
                text=True,
                env={**os.environ, 'MYSQL_PWD': db_params['password']}
            )
        
        if result.returncode != 0:
            error_msg = result.stderr or "未知错误"
            logger.error(f"备份失败: {error_msg}")
            return {
                "code": 500,
                "message": "备份失败，请检查数据库连接和磁盘空间",
                "data": {"backup_file": None}
            }
        
        # 获取文件大小
        file_size = os.path.getsize(backup_file)
        file_size_mb = round(file_size / (1024 * 1024), 2)
        
        logger.info(f"备份成功: {backup_file} ({file_size_mb} MB)")
        
        return {
            "code": 200,
            "message": "完整备份成功",
            "data": {
                "backup_file": backup_file,
                "filename": f"{backup_filename}.sql",
                "size_bytes": file_size,
                "size_mb": file_size_mb,
                "create_time": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                "type": "full"
            }
        }
        
    except Exception as e:
        logger.error(f"备份异常: {str(e)}")
        return {
            "code": 500,
            "message": "备份过程中发生错误，请稍后重试或联系管理员",
            "data": {"backup_file": None}
        }


def backup_single_tables(tables: Optional[List[str]] = None, backup_name: Optional[str] = None) -> Dict[str, Any]:
    """备份指定的表"""
    try:
        ensure_backup_dir()
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_filename = backup_name or f"table_backup_{timestamp}"
        backup_file = os.path.join(BACKUP_DIR, f"{backup_filename}.sql")
        
        db_params = get_db_connection_params()
        
        cmd = [
            "mysqldump",
            f"--host={db_params['host']}",
            f"--port={db_params['port']}",
            f"--user={db_params['user']}",
            f"--password={db_params['password']}",
            "--single-transaction",
            db_params["database"]
        ]
        
        if tables:
            cmd.extend(tables)
        
        with open(backup_file, 'w', encoding='utf-8') as f:
            result = subprocess.run(
                cmd,
                stdout=f,
                stderr=subprocess.PIPE,
                text=True,
                env={**os.environ, 'MYSQL_PWD': db_params['password']}
            )
        
        if result.returncode != 0:
            return {
                "code": 500,
                "message": "表备份失败，请检查表名是否正确",
                "data": {"backup_file": None}
            }
        
        file_size = os.path.getsize(backup_file)
        
        return {
            "code": 200,
            "message": "表备份成功",
            "data": {
                "backup_file": backup_file,
                "filename": f"{backup_filename}.sql",
                "size_bytes": file_size,
                "size_mb": round(file_size / (1024 * 1024), 2),
                "tables": tables or ["all"],
                "create_time": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                "type": "tables"
            }
        }
        
    except Exception as e:
        return {
            "code": 500,
            "message": "备份过程中发生错误，请稍后重试",
            "data": {"backup_file": None}
        }


def list_backups() -> Dict[str, Any]:
    """列出所有备份文件"""
    try:
        ensure_backup_dir()
        
        backups = []
        for filename in os.listdir(BACKUP_DIR):
            if filename.endswith('.sql'):
                filepath = os.path.join(BACKUP_DIR, filename)
                stat = os.stat(filepath)
                
                backups.append({
                    "filename": filename,
                    "full_path": filepath,
                    "size_bytes": stat.st_size,
                    "size_mb": round(stat.st_size / (1024 * 1024), 2),
                    "create_time": datetime.fromtimestamp(stat.st_ctime).strftime('%Y-%m-%d %H:%M:%S'),
                    "modify_time": datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
                })
        
        # 按创建时间倒序排列
        backups.sort(key=lambda x: x['create_time'], reverse=True)
        
        return {
            "code": 200,
            "message": "success",
            "data": {
                "backups": backups,
                "total_count": len(backups),
                "backup_dir": BACKUP_DIR
            }
        }
        
    except Exception as e:
        return {
            "code": 500,
            "message": "获取备份列表失败，请稍后重试",
            "data": {"backups": []}
        }


def delete_backup(filename: str) -> Dict[str, Any]:
    """删除备份文件"""
    try:
        filepath = os.path.join(BACKUP_DIR, filename)
        
        if not os.path.exists(filepath):
            return {
                "code": 404,
                "message": "备份文件不存在"
            }
        
        os.remove(filepath)
        logger.info(f"已删除备份文件: {filename}")
        
        return {
            "code": 200,
            "message": "备份文件已删除"
        }
        
    except Exception as e:
        return {
            "code": 500,
            "message": "删除备份文件失败，请稍后重试"
        }


def restore_backup(backup_file: str, force: bool = False) -> Dict[str, Any]:
    """从备份恢复数据库"""
    try:
        if not os.path.exists(backup_file):
            return {
                "code": 404,
                "message": "备份文件不存在"
            }
        
        if not force:
            return {
                "code": 400,
                "message": "恢复操作需要强制确认"
            }
        
        db_params = get_db_connection_params()
        
        cmd = [
            "mysql",
            f"--host={db_params['host']}",
            f"--port={db_params['port']}",
            f"--user={db_params['user']}",
            f"--password={db_params['password']}",
            db_params["database"]
        ]
        
        logger.warning(f"⚠️  开始从备份恢复数据库: {backup_file}")
        
        with open(backup_file, 'r', encoding='utf-8') as f:
            result = subprocess.run(
                cmd,
                stdin=f,
                stderr=subprocess.PIPE,
                text=True,
                env={**os.environ, 'MYSQL_PWD': db_params['password']}
            )
        
        if result.returncode != 0:
            return {
                "code": 500,
                "message": "数据库恢复失败，请检查备份文件是否完整"
            }
        
        logger.info("✅ 数据库恢复成功")
        
        return {
            "code": 200,
            "message": "数据库恢复成功",
            "data": {
                "restore_file": backup_file,
                "restore_time": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        }
        
    except Exception as e:
        return {
            "code": 500,
            "message": "数据库恢复过程中发生错误，请稍后重试或联系管理员"
        }


def auto_cleanup(keep_count: int = 10) -> Dict[str, Any]:
    """自动清理旧备份，保留最近的N个"""
    try:
        ensure_backup_dir()
        
        # 获取所有备份文件并按时间排序
        backups = []
        for filename in os.listdir(BACKUP_DIR):
            if filename.endswith('.sql'):
                filepath = os.path.join(BACKUP_DIR, filename)
                stat = os.stat(filepath)
                backups.append({
                    "filename": filename,
                    "filepath": filepath,
                    "ctime": stat.st_ctime
                })
        
        backups.sort(key=lambda x: x['ctime'], reverse=True)
        
        # 删除超出保留数量的旧备份
        deleted_count = 0
        if len(backups) > keep_count:
            for backup in backups[keep_count:]:
                os.remove(backup['filepath'])
                deleted_count += 1
                logger.info(f"已删除旧备份: {backup['filename']}")
        
        return {
            "code": 200,
            "message": f"自动清理完成，删除了 {deleted_count} 个旧备份",
            "data": {
                "deleted_count": deleted_count,
                "remaining_count": min(len(backups), keep_count)
            }
        }
        
    except Exception as e:
        return {
            "code": 500,
            "message": "自动清理失败，请检查备份目录权限"
        }


def get_backup_config() -> Dict[str, Any]:
    """获取备份配置"""
    return {
        "auto_backup": False,
        "backup_path": BACKUP_DIR,
        "max_backups": 10,
        "db_type": "mysql"
    }


def get_last_backup_time() -> Optional[str]:
    """获取最后一次备份时间"""
    try:
        ensure_backup_dir()
        
        latest_time = None
        for filename in os.listdir(BACKUP_DIR):
            if filename.endswith('.sql'):
                filepath = os.path.join(BACKUP_DIR, filename)
                ctime = os.path.getctime(filepath)
                if latest_time is None or ctime > latest_time:
                    latest_time = ctime
        
        if latest_time:
            return datetime.fromtimestamp(latest_time).strftime('%Y-%m-%d %H:%M:%S')
        return None
        
    except Exception as e:
        logger.error(f"获取最后备份时间失败: {e}")
        return None


# ==================== 数据清理相关函数 ====================

# 定义配置/系统表白名单（这些表存储系统配置，不应被业务数据清理影响）
CONFIG_TABLES = {
    # 用户与权限
    'user', 'role', 'permission', 'user_role',
    # 系统配置
    'system_config', 'config', 'settings',
    # 操作日志
    'operation_log', 'system_log', 'audit_log',
    # 审批流程
    'approval', 'approval_config', 'workflow_config',
    # 知识库
    'knowledge', 'knowledge_category',
    # 通知
    'notification', 'notification_template', 'message',
    # 报表
    'report_config', 'report_template', 'dashboard_config',
    # 目标管理
    'sales_target', 'target_config',
    # 竞争对手
    'competitor', 'competitor_analysis',
    # 数据字典
    'dictionary', 'data_dictionary', 'dict_item',
    # 其他系统表
    'menu', 'department', 'position',
    'file_upload', 'attachment',
    'schedule_config', 'task_template'
}


def get_all_tables() -> List[Dict[str, Any]]:
    """
    获取数据库中所有表的列表和信息
    区分业务数据表和系统配置表
    """
    try:
        db = SessionLocal()
        inspector = inspect(db.bind)

        tables_info = []
        all_tables = inspector.get_table_names()

        # 排除系统内部表
        exclude_tables = [
            'alembic_version',
            'migrations'
        ]

        for table_name in all_tables:
            if table_name in exclude_tables:
                continue

            # 判断是否为配置/系统表
            is_config = table_name.lower() in {t.lower() for t in CONFIG_TABLES}
            is_user_table = table_name.lower() == 'user'

            # 获取表的行数
            try:
                count_result = db.execute(text(f"SELECT COUNT(*) FROM `{table_name}`"))
                row_count = count_result.scalar()
            except Exception as e:
                logger.warning(f"无法获取表 {table_name} 的行数: {e}")
                row_count = -1

            # 获取列信息
            columns = inspector.get_columns(table_name)

            tables_info.append({
                "table_name": table_name,
                "row_count": row_count,
                "column_count": len(columns),
                "columns": [col['name'] for col in columns],
                "is_config_table": is_config,  # 是否为配置表
                "is_user_table": is_user_table,  # 是否为用户表
                "table_type": "config" if is_config else ("user" if is_user_table else "business"),
                "risk_level": "high" if is_user_table else ("medium" if is_config else "low")
            })

        db.close()

        # 按类型排序：业务表优先，然后是配置表，最后是用户表
        type_order = {"business": 0, "config": 1, "user": 2}
        tables_info.sort(key=lambda x: (type_order.get(x['table_type'], 0), x['table_name']))

        return tables_info

    except Exception as e:
        logger.error(f"获取表列表失败: {e}")
        return []


def preview_cleanup(tables: List[str], conditions: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    预览将要清理的数据量
    返回每个表将要删除的数据行数
    """
    try:
        db = SessionLocal()
        preview_results = {}
        total_rows = 0
        
        for table_name in tables:
            try:
                # 构建基础查询
                query = f"SELECT COUNT(*) FROM `{table_name}`"
                params = {}
                
                # 如果有时间条件，添加WHERE子句
                if conditions and conditions.get('days'):
                    days = conditions['days']
                    # 尝试查找时间列
                    time_column = find_time_column(db, table_name)
                    if time_column:
                        query += f" WHERE `{time_column}` < DATE_SUB(NOW(), INTERVAL :days DAY)"
                        params['days'] = days
                
                result = db.execute(text(query), params)
                count = result.scalar()
                
                preview_results[table_name] = {
                    "table_name": table_name,
                    "affected_rows": count,
                    "condition": f"{days}天前" if conditions and conditions.get('days') else "全部数据"
                }
                total_rows += count
                
            except Exception as e:
                preview_results[table_name] = {
                    "table_name": table_name,
                    "affected_rows": -1,
                    "error": str(e)
                }
        
        db.close()
        
        return {
            "code": 200,
            "message": "success",
            "data": {
                "preview": preview_results,
                "total_affected_rows": total_rows,
                "tables_count": len(tables),
                "warning": f"⚠️ 将要删除约 {total_rows:,} 条数据，此操作不可逆！"
            }
        }
        
    except Exception as e:
        return {
            "code": 500,
            "message": "预览失败，请检查表名是否正确",
            "data": {"preview": {}}
        }


def find_time_column(db, table_name: str) -> Optional[str]:
    """查找表中可能的时间列"""
    common_time_columns = [
        'created_at', 'created_time', 'create_time',
        'updated_at', 'update_time',
        'date', 'time', 'timestamp'
    ]
    
    inspector = inspect(db.bind)
    columns = inspector.get_columns(table_name)
    column_names = [col['name'].lower() for col in columns]
    
    for time_col in common_time_columns:
        if time_col in column_names:
            # 返回原始列名（保持大小写）
            for col in columns:
                if col['name'].lower() == time_col:
                    return col['name']
    
    return None


def execute_cleanup(
    tables: List[str],
    conditions: Optional[Dict[str, Any]] = None,
    backup_before: bool = True,
    operator_id: Optional[int] = None
) -> Dict[str, Any]:
    """
    执行数据清理操作
    
    参数：
    - tables: 要清理的表列表
    - conditions: 清理条件（如天数）
    - backup_before: 是否在清理前自动备份
    - operator_id: 操作人ID
    """
    cleanup_result = {
        "code": 500,
        "backup_result": None,
        "cleanup_details": {},
        "total_deleted": 0,
        "start_time": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        "end_time": None
    }
    
    try:
        # 步骤1：如果需要，先执行备份
        if backup_before:
            logger.info("📦 清理前自动创建备份...")
            backup_name = f"pre_cleanup_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            backup_result = backup_full(backup_name)
            
            if backup_result.get("code") != 200:
                cleanup_result["message"] = "❌ 清理前备份失败，已中止清理操作"
                cleanup_result["backup_result"] = backup_result
                return cleanup_result
            
            cleanup_result["backup_result"] = backup_result
            logger.info(f"✅ 清理前备份完成: {backup_result.get('data', {}).get('filename', 'unknown')}")
        
        # 步骤2：执行数据清理
        db = SessionLocal()
        total_deleted = 0
        
        try:
            for table_name in tables:
                table_result = {
                    "table_name": table_name,
                    "deleted_rows": 0,
                    "status": "pending"
                }
                
                try:
                    # 构建DELETE语句
                    delete_query = f"DELETE FROM `{table_name}`"
                    params = {}
                    
                    if conditions and conditions.get('days'):
                        days = conditions['days']
                        time_column = find_time_column(db, table_name)
                        if time_column:
                            delete_query += f" WHERE `{time_column}` < DATE_SUB(NOW(), INTERVAL :days DAY)"
                            params['days'] = days
                    
                    # 执行删除
                    result = db.execute(text(delete_query), params)
                    deleted_count = result.rowcount
                    db.commit()
                    
                    table_result["deleted_rows"] = deleted_count
                    table_result["status"] = "success"
                    total_deleted += deleted_count
                    
                    logger.info(f"🗑️  表 {table_name}: 删除了 {deleted_count} 条记录")
                    
                except Exception as e:
                    db.rollback()
                    table_result["status"] = "error"
                    table_result["error"] = str(e)
                    logger.error(f"❌ 表 {table_name} 清理失败: {e}")
                
                cleanup_result["cleanup_details"][table_name] = table_result
            
            db.close()
            
        except Exception as e:
            if db.is_active:
                db.rollback()
            db.close()
            raise e
        
        # 步骤3：记录清理历史
        cleanup_result["code"] = 200
        cleanup_result["total_deleted"] = total_deleted
        cleanup_result["end_time"] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cleanup_result["message"] = f"✅ 数据清理完成，共删除 {total_deleted:,} 条记录"
        
        # 保存到历史记录
        save_cleanup_history(cleanup_result, operator_id)
        
        logger.info(f"🎉 数据清理完成！总计删除 {total_deleted:,} 条记录")
        
        return cleanup_result
        
    except Exception as e:
        cleanup_result["message"] = "❌ 数据清理失败，请稍后重试或联系管理员"
        cleanup_result["end_time"] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        logger.error(f"数据清理异常: {e}")
        return cleanup_result


def save_cleanup_history(result: Dict[str, Any], operator_id: Optional[int] = None):
    """保存清理操作历史到JSON文件"""
    try:
        ensure_backup_dir()
        
        history_entry = {
            "id": datetime.now().strftime('%Y%m%d%H%M%S'),
            "timestamp": result.get("end_time") or datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "operator_id": operator_id,
            "backup_file": result.get("backup_result", {}).get("filename") if result.get("backup_result") else None,
            "tables_cleaned": list(result.get("cleanup_details", {}).keys()),
            "total_deleted": result.get("total_deleted", 0),
            "success": result.get("code") == 200,
            "details": result.get("cleanup_details", {})
        }
        
        # 读取现有历史或创建新文件
        history = []
        if os.path.exists(CLEANUP_HISTORY_FILE):
            try:
                with open(CLEANUP_HISTORY_FILE, 'r', encoding='utf-8') as f:
                    history = json.load(f)
            except:
                history = []
        
        # 添加新记录（最多保存100条）
        history.insert(0, history_entry)
        if len(history) > 100:
            history = history[:100]
        
        # 保存历史
        with open(CLEANUP_HISTORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
        
        logger.info(f"✅ 已保存清理操作历史")
        
    except Exception as e:
        logger.error(f"保存清理历史失败: {e}")


def get_cleanup_history(limit: int = 20) -> Dict[str, Any]:
    """获取数据清理历史记录"""
    try:
        if not os.path.exists(CLEANUP_HISTORY_FILE):
            return {
                "code": 200,
                "message": "success",
                "data": {"history": [], "total_count": 0}
            }
        
        with open(CLEANUP_HISTORY_FILE, 'r', encoding='utf-8') as f:
            history = json.load(f)
        
        # 返回最近的N条记录
        return {
            "code": 200,
            "message": "success",
            "data": {"history": history[:limit], "total_count": len(history)}
        }
        
    except Exception as e:
        return {
            "code": 500,
            "message": "获取清理历史失败，请稍后重试",
            "data": {"history": [], "total_count": 0}
        }
