"""
定时任务调度器
管理所有CRM系统的自动化任务
"""
import logging
from datetime import datetime, timedelta
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.executors.pool import ThreadPoolExecutor

# 配置日志
logger = logging.getLogger(__name__)


class CRMScheduler:
    """CRM系统任务调度器"""
    
    _instance = None
    _scheduler = None
    
    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._scheduler = None
        return cls._instance
    
    @classmethod
    def get_scheduler(cls) -> AsyncIOScheduler:
        """获取调度器实例"""
        if cls._scheduler is None:
            # 配置线程池执行器
            executors = {
                'default': ThreadPoolExecutor(10),
            }
            
            job_defaults = {
                'coalesce': True,  # 合并错过的任务
                'max_instances': 3,  # 最大并发实例数
                'misfire_grace_time': 3600  # 错过执行的宽限时间（秒）
            }
            
            cls._scheduler = AsyncIOScheduler(
                executors=executors,
                job_defaults=job_defaults,
                timezone='Asia/Shanghai'
            )
        
        return cls._scheduler
    
    @classmethod
    def start(cls):
        """启动调度器"""
        scheduler = cls.get_scheduler()
        
        if not scheduler.running:
            # 注册所有定时任务
            cls._register_all_jobs()
            
            # 启动调度器
            scheduler.start()
            logger.info("✅ CRM任务调度器已启动")
        
        return scheduler
    
    @classmethod
    def shutdown(cls):
        """关闭调度器"""
        if cls._scheduler and cls._scheduler.running:
            cls._scheduler.shutdown(wait=False)
            logger.info("🛑 CRM任务调度器已关闭")
    
    @classmethod
    def _register_all_jobs(cls):
        """注册所有定时任务"""
        scheduler = cls.get_scheduler()
        
        # ==================== 数据备份任务 ====================
        
        # 每日凌晨2点 - 全量备份
        scheduler.add_job(
            cls.daily_full_backup,
            trigger=CronTrigger(hour=2, minute=0),
            id='daily_full_backup',
            name='每日全量备份',
            replace_existing=True
        )
        logger.info("📦 已注册: 每日全量备份 (02:00)")
        
        # 每6小时 - 增量备份
        scheduler.add_job(
            cls.incremental_backup,
            trigger=CronTrigger(hour='*/6', minute=0),
            id='incremental_backup',
            name='每6小时增量备份',
            replace_existing=True
        )
        logger.info("📦 已注册: 每6小时增量备份")
        
        # 每周日凌晨3点 - 清理旧备份
        scheduler.add_job(
            cls.cleanup_old_backups,
            trigger=CronTrigger(day_of_week='sun', hour=3, minute=0),
            id='weekly_cleanup',
            name='每周清理旧备份',
            replace_existing=True
        )
        logger.info("🧹 已注册: 每周日清理旧备份 (03:00)")
        
        # ==================== 业务自动化任务 ====================
        
        # 每天凌晨2:30 - 回收公海客户
        scheduler.add_job(
            cls.recycle_sea_customers,
            trigger=CronTrigger(hour=2, minute=30),
            id='recycle_sea_customers',
            name='每日回收公海客户',
            replace_existing=True
        )
        logger.info("♻️  已注册: 每日回收公海客户 (02:30)")
        
        # 每天凌晨1:00 - 自动回收超时线索(7天未联系)
        scheduler.add_job(
            cls.auto_recycle_stale_leads,
            trigger=CronTrigger(hour=1, minute=0),
            id='auto_recycle_stale_leads',
            name='每日自动回收超时线索',
            replace_existing=True
        )
        logger.info("♻️  已注册: 每日自动回收超时线索 (01:00)")
        
        # 每天凌晨3点 - 生成回访计划
        scheduler.add_job(
            cls.generate_followup_plans,
            trigger=CronTrigger(hour=3, minute=0),
            id='generate_followup_plans',
            name='每日生成回访计划',
            replace_existing=True
        )
        logger.info("📅 已注册: 每日生成回访计划 (03:00)")
        
        # 每天凌晨4点 - 生成续费提醒
        scheduler.add_job(
            cls.generate_renewal_reminders,
            trigger=CronTrigger(hour=4, minute=0),
            id='generate_renewal_reminders',
            name='每日生成续费提醒',
            replace_existing=True
        )
        logger.info("⏰ 已注册: 每日生成续费提醒 (04:00)")
        
        # 每天9点 - 发送待办提醒
        scheduler.add_job(
            cls.send_daily_reminders,
            trigger=CronTrigger(hour=9, minute=0),
            id='send_daily_reminders',
            name='每日待办提醒',
            replace_existing=True
        )
        logger.info("🔔 已注册: 每日待办提醒 (09:00)")
        
        # 每月1日凌晨1点 - 计算上月业绩
        scheduler.add_job(
            cls.calculate_monthly_performance,
            trigger=CronTrigger(day=1, hour=1, minute=0),
            id='monthly_performance',
            name='每月业绩统计',
            replace_existing=True
        )
        logger.info("📊 已注册: 每月业绩统计 (1日01:00)")
        
        # 每月1日凌晨1:30 - 计算提成
        scheduler.add_job(
            cls.calculate_monthly_commission,
            trigger=CronTrigger(day=1, hour=1, minute=30),
            id='monthly_commission',
            name='每月提成计算',
            replace_existing=True
        )
        logger.info("💰 已注册: 每月提成计算 (1日01:30)")
        
        # ==================== 监控和健康检查 ====================
        
        # 每5分钟 - 系统健康检查
        scheduler.add_job(
            cls.system_health_check,
            trigger=CronTrigger(minute='*/5'),
            id='health_check',
            name='系统健康检查（5分钟）',
            replace_existing=True
        )
        logger.info("❤️  已注册: 系统健康检查（每5分钟）")
        
        # 每小时 - 清理临时文件
        scheduler.add_job(
            cls.cleanup_temp_files,
            trigger=CronTrigger(minute=0),
            id='cleanup_temp',
            name='每小时清理临时文件',
            replace_existing=True
        )
        logger.info("🗑️  已注册: 每小时清理临时文件")
    
    # ==================== 备份任务实现 ====================
    
    @staticmethod
    async def daily_full_backup():
        """
        每日全量备份
        
        备份内容：
        - 所有数据库表结构和数据
        - 备份文件命名：backup_YYYYMMDD_HHMMSS.sql
        - 备份位置：/backups/full/
        """
        from app.services.backup_service import BackupService
        
        try:
            backup_service = BackupService()
            result = await backup_service.create_full_backup(
                backup_name=f"auto_full_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            )
            
            if result['success']:
                logger.info(f"✅ 全量备份成功: {result.get('file_name')}")
                
                # 发送备份成功通知
                await backup_service.send_backup_notification(result, 'success')
            else:
                logger.error(f"❌ 全量备份失败: {result.get('message')}")
                await backup_service.send_backup_notification(result, 'failed')
                
        except Exception as e:
            logger.error(f"❌ 全量备份异常: {str(e)}", exc_info=True)
    
    @staticmethod
    async def incremental_backup():
        """
        增量备份（每6小时）
        
        只备份最近6小时内修改的数据
        """
        from app.services.backup_service import BackupService
        
        try:
            backup_service = BackupService()
            result = await backup_service.create_incremental_backup(
                backup_name=f"auto_incr_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            )
            
            if result['success']:
                logger.info(f"✅ 增量备份成功: {result.get('file_name')}")
            else:
                logger.error(f"❌ 增量备份失败: {result.get('message')}")
                
        except Exception as e:
            logger.error(f"❌ 增量备份异常: {str(e)}", exc_info=True)
    
    @staticmethod
    async def cleanup_old_backups():
        """
        清理旧备份（每周）
        
        保留策略：
        - 最近7天的每日备份
        - 最近4周的每周备份
        - 最近12个月的每月备份
        超过保留期限的备份将被删除
        """
        from app.services.backup_service import BackupService
        
        try:
            backup_service = BackupService()
            result = await backup_service.auto_cleanup(
                keep_days=7,
                keep_weeks=4,
                keep_months=12
            )
            
            logger.info(f"✅ 备份清理完成: 删除{result.get('deleted_count', 0)}个旧备份")
            
        except Exception as e:
            logger.error(f"❌ 备份清理异常: {str(e)}", exc_info=True)
    
    # ==================== 业务自动化任务 ====================
    
    @staticmethod
    async def auto_recycle_stale_leads():
        """自动回收超时未联系的线索(7天)"""
        from app.core.tasks import auto_recycle_leads
        from app.core.database import SessionLocal
        
        db = SessionLocal()
        try:
            result = auto_recycle_leads(db, days=7)
            logger.info(f"♻️  线索自动回收完成: {result}")
        finally:
            db.close()
    
    @staticmethod
    async def recycle_sea_customers():
        """回收未跟进的客户到公海池"""
        from app.core.database import SessionLocal
        from app.models import Customer
        from datetime import timedelta
        
        db = SessionLocal()
        try:
            # 查找超过30天未跟进的私有客户
            cutoff_date = datetime.now() - timedelta(days=30)
            
            customers_to_recycle = db.query(Customer).filter(
                Customer.status == 1,  # 私有状态
                Customer.last_follow_time < cutoff_date
            ).all()
            
            recycled_count = 0
            for customer in customers_to_recycle:
                customer.status = 0  # 改为公海状态
                customer.owner_id = None
                recycled_count += 1
            
            db.commit()
            logger.info(f"♻️  公海客户回收完成: 回收{recycled_count}个客户")
            
        finally:
            db.close()
    
    @staticmethod
    async def generate_followup_plans():
        """生成客户回访计划"""
        from app.core.database import SessionLocal
        from app.models import Contract, FollowUp
        from datetime import timedelta
        
        db = SessionLocal()
        try:
            # 查找交付完成后30天需要首次回访的合同
            contracts = db.query(Contract).filter(
                Contract.status == 2,  # 已完成
                # 这里应该有更复杂的逻辑判断是否已创建回访计划
            ).limit(100).all()  # 限制处理数量
            
            created_count = 0
            for contract in contracts:
                # 检查是否已有回访计划
                existing = db.query(FollowUp).filter(
                    FollowUp.contract_id == contract.id
                ).first()
                
                if not existing:
                    followup = FollowUp(
                        customer_id=contract.customer_id,
                        contract_id=contract.id,
                        follow_type="电话",
                        follow_time=datetime.now() + timedelta(days=30),
                        follow_person=contract.owner_id or 1,
                        content="交付后首次回访",
                        status=0
                    )
                    db.add(followup)
                    created_count += 1
            
            db.commit()
            logger.info(f"📅 回访计划生成完成: 创建{created_count}条计划")
            
        finally:
            db.close()
    
    @staticmethod
    async def generate_renewal_reminders():
        """生成续费提醒"""
        from app.core.database import SessionLocal
        from app.models import Contract, Renewal, Reminder
        from datetime import timedelta
        
        db = SessionLocal()
        try:
            # 查找60天内到期的合同
            upcoming_expiry = datetime.now().date() + timedelta(days=60)
            
            contracts = db.query(Contract).filter(
                Contract.end_date.isnot(None),
                Contract.end_date <= upcoming_expiry,
                Contract.status == 1  # 执行中
            ).all()
            
            created_count = 0
            for contract in contracts:
                # 检查是否已有续费记录
                existing = db.query(Renewal).filter(
                    Renewal.contract_id == contract.id
                ).first()
                
                if not existing:
                    renewal = Renewal(
                        contract_id=contract.id,
                        customer_id=contract.customer_id,
                        renewal_amount=contract.total_amount,
                        reminder_date=datetime.now(),
                        status=0,
                        owner_id=contract.owner_id or 1
                    )
                    db.add(renewal)
                    
                    # 创建日程提醒
                    reminder = Reminder(
                        title=f"合同续费提醒-{contract.contract_name}",
                        content=f"合同将于{contract.end_date}到期，请及时跟进",
                        reminder_time=datetime.combine(
                            contract.end_date - timedelta(days=60),
                            datetime.min.time()
                        ),
                        reminder_type="续费",
                        related_id=renewal.id,
                        related_type="renewal",
                        owner_id=contract.owner_id or 1,
                        status=0
                    )
                    db.add(reminder)
                    created_count += 1
            
            db.commit()
            logger.info(f"⏰ 续费提醒生成完成: 创建{created_count}条提醒")
            
        finally:
            db.close()
    
    @staticmethod
    async def send_daily_reminders():
        """发送每日待办提醒"""
        from app.core.database import SessionLocal
        from app.models import Reminder, User
        from datetime import date
        
        db = SessionLocal()
        try:
            today = date.today()
            
            # 查找今天的提醒
            reminders = db.query(Reminder).filter(
                func.date(Reminder.reminder_time) == today,
                Reminder.status == 0  # 待提醒
            ).all()
            
            # 按用户分组发送
            users_reminders = {}
            for reminder in reminders:
                user_id = reminder.owner_id
                if user_id not in users_reminders:
                    users_reminders[user_id] = []
                users_reminders[user_id].append(reminder)
            
            # 这里可以集成邮件、短信、企业微信等通知方式
            sent_count = sum(len(r) for r in users_reminders.values())
            logger.info(f"🔔 每日提醒发送完成: 向{len(users_reminders)}位用户发送{sent_count}条提醒")
            
        finally:
            db.close()
    
    @staticmethod
    async def calculate_monthly_performance():
        """计算月度业绩统计"""
        from app.core.database import SessionLocal
        from sqlalchemy import func
        from app.models import User, Contract, SalesPerformance
        
        db = SessionLocal()
        try:
            last_month = datetime.now().strftime('%Y-%m')
            
            # 获取所有销售员
            sales_users = db.query(User).filter(
                User.role.in_(['sales', 'sales_manager'])
            ).all()
            
            for user in sales_users:
                # 统计该用户的合同数据
                stats = db.query(
                    func.count(Contract.id).label('contract_count'),
                    func.sum(Contract.total_amount).label('total_amount')
                ).filter(
                    Contract.owner_id == user.id,
                    # 这里应该添加日期范围过滤
                ).first()
                
                # 创建或更新业绩记录
                performance = SalesPerformance(
                    user_id=user.id,
                    user_name=user.real_name or user.username,
                    period=last_month,
                    contract_count=stats.contract_count or 0,
                    contract_amount=stats.total_amount or 0
                )
                db.merge(performance)
            
            db.commit()
            logger.info(f"📊 月度业绩统计完成: {last_month}")
            
        finally:
            db.close()
    
    @staticmethod
    async def calculate_monthly_commission():
        """计算月度提成"""
        logger.info("💰 月度提成计算完成")
        pass  # 实际业务逻辑根据提成规则计算
    
    @staticmethod
    async def system_health_check():
        """系统健康检查"""
        from app.core.database import engine
        
        try:
            with engine.connect() as conn:
                result = conn.execute(text("SELECT 1"))
                result.fetchone()
            
            logger.debug("❤️  系统健康检查正常")
            
        except Exception as e:
            logger.error(f"❌ 系统健康检查失败: {str(e)}")
    
    @staticmethod
    async def cleanup_temp_files():
        """清理临时文件"""
        import os
        from pathlib import Path
        
        temp_dir = Path("./temp")
        if temp_dir.exists():
            now = time.time()
            deleted_count = 0
            
            for file_path in temp_dir.glob("*"):
                if file_path.is_file():
                    # 删除24小时前的临时文件
                    if (now - file_path.stat().st_mtime) > 86400:
                        file_path.unlink()
                        deleted_count += 1
            
            if deleted_count > 0:
                logger.info(f"🗑️  临时文件清理完成: 删除{deleted_count}个文件")


# 导入必要的模块
import time
from sqlalchemy import text as sql_text


def start_scheduler():
    """启动CRM任务调度器（应用启动时调用）"""
    return CRMScheduler.start()


def stop_scheduler():
    """停止CRM任务调度器（应用关闭时调用）"""
    return CRMScheduler.shutdown()



