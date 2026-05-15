"""
定时任务模块 - 用于自动回收超时线索/客户
"""
import logging
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models import Lead, Customer
from app.core.database import SessionLocal

logger = logging.getLogger(__name__)


def auto_recycle_leads(db: Session, days: int = 7):
    """
    自动回收超时未联系的线索
    规则: 线索创建后超过7天且状态为新建(0)或已联系(1),自动标记为无效(3)并移入公海池
    """
    cutoff_time = datetime.now() - timedelta(days=days)
    stale_leads = db.query(Lead).filter(
        Lead.status.in_([0, 1]),
        Lead.create_time <= cutoff_time
    ).all()

    if not stale_leads:
        logger.info(f"[自动回收] 无超时线索需要回收")
        return {"recycled_leads": 0, "recycled_customers": 0}

    logger.info(f"[自动回收] 发现 {len(stale_leads)} 条超时线索, 开始回收...")
    recycled_count = 0

    for lead in stale_leads:
        try:
            old_status = lead.status
            lead.status = 3
            old_remark = lead.remark or ""
            lead.remark = old_remark + f"\n[系统回收 {datetime.now().strftime('%Y-%m-%d %H:%M')}] 超时{days}天未联系, 自动标记为无效"

            logger.info(f"[线索回收] ID={lead.id}, 公司={lead.company_name}, 原状态={old_status}→3")
            recycled_count += 1
        except Exception as e:
            logger.error(f"[线索回收失败] ID={lead.id}, 错误: {str(e)}")

    db.commit()
    logger.info(f"[自动回收] 线索回收完成, 共回收 {recycled_count} 条")
    return {"recycled_leads": recycled_count, "recycled_customers": 0}


def auto_recycle_customers(db: Session, days: int = 30):
    """
    自动回收超时未跟进的客户到公海池
    规则: 客户超过30天未跟进,自动释放到公海池
    """
    cutoff_time = datetime.now() - timedelta(days=days)
    stale_customers = db.query(Customer).filter(
        Customer.status == 1,
        Customer.owner_id.isnot(None),
        Customer.last_follow_time <= cutoff_time
    ).all()

    if not stale_customers:
        logger.info(f"[自动回收] 无超时客户需要回收")
        return {"recycled_leads": 0, "recycled_customers": 0}

    logger.info(f"[自动回收] 发现 {len(stale_customers)} 个超时客户, 开始回收到公海池...")
    recycled_count = 0

    for customer in stale_customers:
        try:
            old_owner = customer.owner_id
            customer.owner_id = None
            old_remark = customer.remark or ""
            customer.remark = old_remark + f"\n[系统回收 {datetime.now().strftime('%Y-%m-%d %H:%M')}] 超时{days}天未跟进, 自动释放到公海池, 原负责人={old_owner}"

            logger.info(f"[客户回收] ID={customer.id}, 公司={customer.company_name}, 原负责人={old_owner}→公海")
            recycled_count += 1
        except Exception as e:
            logger.error(f"[客户回收失败] ID={customer.id}, 错误: {str(e)}")

    db.commit()
    logger.info(f"[自动回收] 客户回收完成, 共回收 {recycled_count} 个到公海池")
    return {"recycled_leads": 0, "recycled_customers": recycled_count}


def run_all_recycle_tasks():
    """
    运行所有回收任务
    """
    db = SessionLocal()
    try:
        logger.info("=" * 50)
        logger.info("[定时任务] 开始执行自动回收任务")
        logger.info("=" * 50)

        lead_result = auto_recycle_leads(db, days=7)
        customer_result = auto_recycle_customers(db, days=30)

        logger.info(f"[定时任务] 回收任务执行完成: {lead_result}, {customer_result}")
        logger.info("=" * 50)
    except Exception as e:
        logger.error(f"[定时任务] 回收任务执行失败: {str(e)}")
    finally:
        db.close()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    run_all_recycle_tasks()
