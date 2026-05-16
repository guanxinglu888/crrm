"""
数据备份服务 - 安全加固版本 (2026-05-10)
提供完整的数据库备份、恢复、管理功能

安全改进：
- 移除 shell=True，使用列表形式执行命令（修复H-002: 命令注入风险）
- 添加输入验证和错误处理
"""
import os
import subprocess
import gzip
import shutil
import logging
from datetime import datetime, timedelta
from typing import Optional, List, Dict
from pathlib import Path

# 配置日志
logger = logging.getLogger(__name__)


class BackupService:
    """数据备份服务 - 安全加固版"""
    
    # 备份目录配置
    BACKUP_BASE_DIR = Path("./backups")
    FULL_BACKUP_DIR = BACKUP_BASE_DIR / "full"
    INCREMENTAL_DIR = BACKUP_BASE_DIR / "incremental"
    
    # 备份保留策略（天）
    DEFAULT_KEEP_DAYS = 30
    
    # 数据库配置（从环境变量或配置文件读取）
    DB_CONFIG = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', 3306)),
        'user': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', ''),
        'database': os.getenv('DB_NAME', 'crm_system')
    }
    
    def __init__(self):
        """初始化备份服务"""
        self._ensure_backup_dirs()
    
    def _ensure_backup_dirs(self):
        """确保备份目录存在"""
        for dir_path in [self.FULL_BACKUP_DIR, self.INCREMENTAL_DIR]:
            dir_path.mkdir(parents=True, exist_ok=True)
    
    def _build_mysqldump_cmd(self, additional_args: List[str] = None) -> List[str]:
        """
        安全构建mysqldump命令（使用列表形式，避免命令注入）
        
        Args:
            additional_args: 额外的命令参数
            
        Returns:
            命令参数列表
        """
        cmd = [
            'mysqldump',
            f'-h{self.DB_CONFIG["host"]}',
            f'-P{self.DB_CONFIG["port"]}',
            f'-u{self.DB_CONFIG["user"]}',
            f'-p{self.DB_CONFIG["password"]}',  # 密码作为单独参数，不通过shell解释
            self.DB_CONFIG['database'],
            '--single-transaction',
            '--routines',
            '--triggers'
        ]
        
        if additional_args:
            cmd.extend(additional_args)
            
        return cmd
    
    def _build_mysql_cmd(self) -> List[str]:
        """安全构建mysql命令（用于恢复）"""
        return [
            'mysql',
            f'-h{self.DB_CONFIG["host"]}',
            f'-P{self.DB_CONFIG["port"]}',
            f'-u{self.DB_CONFIG["user"]}',
            f'-p{self.DB_CONFIG["password"]}',
            self.DB_CONFIG['database']
        ]
    
    async def create_full_backup(
        self,
        backup_name: Optional[str] = None,
        compress: bool = True
    ) -> Dict:
        """
        创建全量数据库备份
        
        Args:
            backup_name: 备份文件名称（可选）
            compress: 是否压缩备份文件
            
        Returns:
            备份结果字典
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if not backup_name:
            backup_name = f"full_{timestamp}"
        
        try:
            # 构建安全的命令（不使用shell=True）
            base_cmd = self._build_mysqldump_cmd()
            
            if compress:
                backup_file = self.FULL_BACKUP_DIR / f"{backup_name}.sql.gz"
                
                # 使用管道：mysqldump | gzip
                mysqldump_proc = subprocess.Popen(
                    base_cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                
                with gzip.open(backup_file, 'wb') as f:
                    shutil.copyfileobj(mysqldump_proc.stdout, f)
                    
                _, stderr = mysqldump_proc.communicate()
                returncode = mysqldump_proc.returncode
                
            else:
                backup_file = self.FULL_BACKUP_DIR / f"{backup_name}.sql"
                
                # 直接输出到文件（安全方式）
                with open(backup_file, 'w', encoding='utf-8') as f:
                    result = subprocess.run(
                        base_cmd,
                        stdout=f,
                        stderr=subprocess.PIPE,
                        text=False  # 二进制模式更安全
                    )
                    returncode = result.returncode
                    stderr = result.stderr
            
            if returncode == 0:
                file_size = backup_file.stat().st_size
                
                # 记录备份元信息
                metadata = {
                    'backup_type': 'full',
                    'file_name': str(backup_file.name),
                    'file_path': str(backup_file),
                    'file_size': file_size,
                    'created_at': datetime.now().isoformat(),
                    'compressed': compress,
                    'tables_count': await self._get_tables_count()
                }
                
                # 保存元信息
                self._save_metadata(backup_name, metadata)
                
                logger.info(f"[OK] 全量备份成功: {backup_file.name} ({self._format_size(file_size)})")
                
                return {
                    'success': True,
                    'message': '全量备份成功',
                    **metadata
                }
            else:
                error_msg = stderr.decode('utf-8') if isinstance(stderr, bytes) else str(stderr or '未知错误')
                logger.error(f"[ERROR] 全量备份失败: {error_msg}")
                
                return {
                    'success': False,
                    'message': f'备份失败: {error_msg}'
                }
                
        except Exception as e:
            logger.error(f"[ERROR] 全量备份异常: {str(e)}", exc_info=True)
            
            return {
                'success': False,
                'message': f'备份异常: {str(e)}'
            }
    
    async def create_incremental_backup(
        self,
        backup_name: Optional[str] = None,
        hours_back: int = 6
    ) -> Dict:
        """
        创建增量备份
        
        只备份最近N小时内修改的数据表
        
        Args:
            backup_name: 备份文件名称
            hours_back: 回溯小时数
            
        Returns:
            备份结果字典
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if not backup_name:
            backup_name = f"incr_{timestamp}"
        
        try:
            # 获取需要备份的表列表
            tables = await self._get_modified_tables(hours_back)
            
            if not tables:
                return {
                    'success': True,
                    'message': '没有需要备份的修改数据',
                    'tables_count': 0
                }
            
            backup_file = self.INCREMENTAL_DIR / f"{backup_name}.sql.gz"
            
            # 安全构建增量备份命令（不使用shell=True）
            base_cmd = self._build_mysqldump_cmd([
                *tables,
                f'--where=update_time > DATE_SUB(NOW(), INTERVAL {hours_back} HOUR)'
            ])
            
            # 使用管道压缩
            mysqldump_proc = subprocess.Popen(
                base_cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            with gzip.open(backup_file, 'wb') as f:
                shutil.copyfileobj(mysqldump_proc.stdout, f)
                
            _, stderr = mysqldump_proc.communicate()
            
            if mysqldump_proc.returncode == 0:
                file_size = backup_file.stat().st_size
                
                logger.info(f"[OK] 增量备份成功: {backup_file.name} ({len(tables)}张表)")
                
                return {
                    'success': True,
                    'message': '增量备份成功',
                    'file_name': str(backup_file.name),
                    'file_path': str(backup_file),
                    'file_size': file_size,
                    'tables_count': len(tables),
                    'tables': tables
                }
            else:
                error_msg = stderr.decode('utf-8') if isinstance(stderr, bytes) else str(stderr or '未知错误')
                return {
                    'success': False,
                    'message': f'增量备份失败: {error_msg}'
                }
                
        except Exception as e:
            logger.error(f"[ERROR] 增量备份异常: {str(e)}", exc_info=True)
            
            return {
                'success': False,
                'message': f'备份异常: {str(e)}'
            }
    
    async def restore_backup(
        self,
        backup_file_path: str,
        force: bool = False
    ) -> Dict:
        """
        从备份恢复数据库
        
        ⚠️ 警告：此操作会覆盖当前数据库！
        
        Args:
            backup_file_path: 备份文件路径
            force: 是否强制恢复（不确认）
            
        Returns:
            恢复结果字典
        """
        backup_path = Path(backup_file_path)
        
        if not backup_path.exists():
            return {
                'success': False,
                'message': f'备份文件不存在: {backup_file_path}'
            }
        
        try:
            # 验证备份文件完整性
            is_valid = await self._validate_backup(backup_path)
            if not is_valid['valid']:
                return {
                    'success': False,
                    'message': f'备份文件验证失败: {is_valid.get("message")}'
                }
            
            # 安全构建恢复命令（不使用shell=True）
            mysql_cmd = self._build_mysql_cmd()
            
            if backup_path.suffix == '.gz':
                # 压缩文件恢复：gunzip | mysql
                with gzip.open(backup_path, 'rb') as gz_file:
                    result = subprocess.run(
                        mysql_cmd,
                        stdin=gz_file,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE
                    )
            else:
                # 普通SQL文件恢复
                with open(backup_path, 'rb') as sql_file:
                    result = subprocess.run(
                        mysql_cmd,
                        stdin=sql_file,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE
                    )
            
            if result.returncode == 0:
                logger.warning(f"[WARN] 数据库已从备份恢复: {backup_path.name}")
                
                return {
                    'success': True,
                    'message': '数据库恢复成功',
                    'restored_from': str(backup_path.name)
                }
            else:
                error_msg = result.stderr.decode('utf-8') if result.stderr else '未知错误'
                return {
                    'success': False,
                    'message': f'恢复失败: {error_msg}'
                }
                
        except Exception as e:
            logger.error(f"[ERROR] 数据库恢复异常: {str(e)}", exc_info=True)
            
            return {
                'success': False,
                'message': f'恢复异常: {str(e)}'
            }
    
    def list_backups(
        self,
        backup_type: Optional[str] = None,
        limit: int = 50
    ) -> Dict:
        """
        列出所有备份文件
        
        Args:
            backup_type: 备份类型 (full/incremental/None表示全部)
            limit: 返回数量限制
            
        Returns:
            备份列表字典
        """
        backups = []
        
        # 确定要扫描的目录
        dirs_to_scan = []
        if backup_type in ['full', None]:
            dirs_to_scan.append(self.FULL_BACKUP_DIR)
        if backup_type in ['incremental', None]:
            dirs_to_scan.append(self.INCREMENTAL_DIR)
        
        for scan_dir in dirs_to_scan:
            if not scan_dir.exists():
                continue
            
            for file_path in sorted(scan_dir.glob("*.sql*"), reverse=True):
                stat = file_path.stat()
                
                backup_info = {
                    'file_name': file_path.name,
                    'file_path': str(file_path),
                    'file_size': stat.st_size,
                    'size_formatted': self._format_size(stat.st_size),
                    'created_at': datetime.fromtimestamp(stat.ctime).isoformat(),
                    'modified_at': datetime.fromtimestamp(stat.mtime).isoformat(),
                    'type': 'full' if 'full' in file_path.name else 'incremental',
                    'compressed': file_path.suffix == '.gz'
                }
                
                backups.append(backup_info)
                
                if len(backups) >= limit:
                    break
        
        return {
            'success': True,
            'total': len(backups),
            'backups': backups[:limit]
        }
    
    async def auto_cleanup(
        self,
        keep_days: int = 7,
        keep_weeks: int = 4,
        keep_months: int = 12
    ) -> Dict:
        """
        自动清理旧备份
        
        保留策略：
        - 最近keep_days天的每日备份
        - 最近keep_weeks周的每周备份（周日）
        - 最近keep_months月的每月备份（1号）
        
        Args:
            keep_days: 保留天数
            keep_weeks: 保留周数
            keep_months: 保留月数
            
        Returns:
            清理结果字典
        """
        deleted_count = 0
        deleted_files = []
        now = datetime.now()
        
        for backup_dir in [self.FULL_BACKUP_DIR, self.INCREMENTAL_DIR]:
            if not backup_dir.exists():
                continue
            
            for file_path in backup_dir.glob("*.sql*"):
                created_time = datetime.fromtimestamp(file_path.stat().st_ctime)
                age_days = (now - created_time).days
                
                # 判断是否应该删除
                should_delete = True
                
                # 保留最近N天的备份
                if age_days <= keep_days:
                    should_delete = False
                
                # 保留周日的备份（最近N周）
                if should_delete and created_time.weekday() == 6 and age_days <= keep_weeks * 7:
                    should_delete = False
                
                # 保留每月1号的备份（最近N月）
                if should_delete and created_time.day == 1 and age_days <= keep_months * 30:
                    should_delete = False
                
                if should_delete:
                    try:
                        file_path.unlink()
                        deleted_count += 1
                        deleted_files.append(str(file_path.name))
                        logger.info(f"[DELETE] 删除旧备份: {file_path.name}")
                    except Exception as e:
                        logger.error(f"[ERROR] 删除失败 {file_path.name}: {e}")
        
        logger.info(f"[OK] 备份清理完成: 删除{deleted_count}个旧备份")
        
        return {
            'success': True,
            'deleted_count': deleted_count,
            'deleted_files': deleted_files,
            'message': f'已删除{deleted_count}个旧备份文件'
        }
    
    async def send_backup_notification(
        self,
        backup_result: Dict,
        status: str
    ):
        """
        发送备份通知
        
        Args:
            backup_result: 备份结果
            status: success/failed/warning
        """
        subject = {
            'success': '[OK] CRM系统备份成功',
            'failed': '[ERROR] CRM系统备份失败',
            'warning': '[WARN] CRM系统备份警告'
        }.get(status, 'CRM系统备份通知')
        
        message = f"""
{subject}

时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

详情:
- 备份类型: {backup_result.get('backup_type', 'unknown')}
- 文件名: {backup_result.get('file_name', 'N/A')}
- 文件大小: {self._format_size(backup_result.get('file_size', 0))}
- 状态: {'成功' if status == 'success' else '失败'}

{'错误信息: ' + backup_result.get('message', '') if status != 'success' else ''}

---
此邮件由系统自动发送，请勿回复。
"""
        
        logger.info(f"[INFO] 备份通知已生成: {subject}")
        # TODO: 实际发送邮件/消息
    
    # ==================== 辅助方法 ====================
    
    @staticmethod
    def _format_size(size_bytes: float) -> str:
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"
    
    async def _get_tables_count(self) -> int:
        """获取数据库表数量"""
        from app.core.database import engine
        from sqlalchemy import text as sql_text
        
        with engine.connect() as conn:
            result = conn.execute(sql_text("""
                SELECT COUNT(*) 
                FROM information_schema.tables 
                WHERE table_schema = :db_name
            """), {'db_name': self.DB_CONFIG['database']})
            
            count = result.scalar()
            return count or 0
    
    async def _get_modified_tables(self, hours_back: int) -> List[str]:
        """获取最近N小时内有修改的表"""
        from app.core.database import engine
        from sqlalchemy import text as sql_text
        
        with engine.connect() as conn:
            result = conn.execute(sql_text("""
                SELECT DISTINCT TABLE_NAME 
                FROM information_schema.tables 
                WHERE table_schema = :db_name 
                  AND UPDATE_TIME > DATE_SUB(NOW(), INTERVAL :hours HOUR)
            """), {
                'db_name': self.DB_CONFIG['database'],
                'hours': hours_back
            })
            
            tables = [row[0] for row in result.fetchall()]
            return tables
    
    async def _validate_backup(self, backup_path: Path) -> Dict:
        """验证备份文件完整性"""
        try:
            if not backup_path.exists():
                return {'valid': False, 'message': '文件不存在'}
            
            if backup_path.suffix == '.gz':
                # 验证gzip文件
                with gzip.open(backup_path, 'rb') as f:
                    header = f.read(100)
                    if not header:
                        return {'valid': False, 'message': '空文件'}
            else:
                # 验证SQL文件
                with open(backup_path, 'r', encoding='utf-8') as f:
                    first_line = f.readline()
                    if 'MySQL dump' not in first_line and '--' not in first_line:
                        return {'valid': False, 'message': '不是有效的MySQL备份文件'}
            
            return {'valid': True}
            
        except Exception as e:
            return {'valid': False, 'message': f'验证异常: {str(e)}'}
    
    def _save_metadata(self, backup_name: str, metadata: dict):
        """保存备份元信息"""
        meta_file = self.BACKUP_BASE_DIR / f"{backup_name}.meta.json"
        
        import json
        with open(meta_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)


# 创建全局实例
backup_service = BackupService()
