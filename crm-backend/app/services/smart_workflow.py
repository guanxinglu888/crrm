"""
CRM智能业务流程引擎
让业务流程更智能、更简单

核心设计理念：
1. 自动化触发 - 基于事件、时间、数据变化自动执行
2. 智能推荐 - AI推荐下一个最佳行动
3. 异常预警 - 自动检测流程异常并预警
4. 简化操作 - 一键操作，减少点击
5. 灵活配置 - 所有日期和参数都可通过配置自定义
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
import logging
import json

logger = logging.getLogger(__name__)


class WorkflowConfigService:
    """工作流配置服务 - 从数据库读取配置"""
    
    _config_cache = {}
    _cache_time = None
    _cache_duration = 300  # 缓存5分钟
    
    @classmethod
    def get_config(cls, db: Session, config_key: str, default=None):
        """获取配置值，支持缓存"""
        from app.models.workflow_config import WorkflowConfig
        
        now = datetime.now()
        if cls._cache_time and (now - cls._cache_time).seconds < cls._cache_duration:
            if config_key in cls._config_cache:
                return cls._config_cache[config_key]
        else:
            cls._config_cache = {}
            cls._cache_time = now
        
        config = db.query(WorkflowConfig).filter(
            WorkflowConfig.config_key == config_key,
            WorkflowConfig.is_enabled == True
        ).first()
        
        if config:
            value = config.to_dict().get('config_value')
            cls._config_cache[config_key] = value
            return value
        
        return default
    
    @classmethod
    def get_configs_by_category(cls, db: Session, category: str) -> Dict:
        """获取某个分类的所有配置"""
        from app.models.workflow_config import WorkflowConfig
        
        configs = db.query(WorkflowConfig).filter(
            WorkflowConfig.category == category,
            WorkflowConfig.is_enabled == True
        ).all()
        
        result = {}
        for config in configs:
            result[config.config_key] = config.to_dict()
        
        return result
    
    @classmethod
    def get_delivery_template(cls, db: Session, template_category: str = None) -> Dict:
        """获取交付阶段模板"""
        from app.models.workflow_config import DeliveryPhaseTemplate
        
        query = db.query(DeliveryPhaseTemplate).filter(DeliveryPhaseTemplate.is_active == True)
        
        if template_category:
            query = query.filter(DeliveryPhaseTemplate.template_category == template_category)
        
        template = query.order_by(DeliveryPhaseTemplate.is_default.desc()).first()
        
        if template:
            return template.to_dict()
        
        return None
    
    @classmethod
    def get_followup_template(cls, db: Session) -> List[Dict]:
        """获取回访模板"""
        from app.models.workflow_config import FollowupTemplate
        
        templates = db.query(FollowupTemplate).filter(
            FollowupTemplate.is_active == True
        ).order_by(FollowupTemplate.is_default.desc()).all()
        
        return [t.to_dict() for t in templates]
    
    @classmethod
    def clear_cache(cls):
        """清除配置缓存"""
        cls._config_cache = {}
        cls._cache_time = None


class SmartWorkflowEngine:
    """
    智能工作流引擎
    
    核心功能：
    1. 事件驱动自动化 - 基于用户行为/数据变化触发
    2. 智能提醒 - 在正确的时间提醒正确的人
    3. 流程优化建议 - AI分析并推荐最佳行动
    4. 异常检测 - 自动发现流程问题
    5. 灵活配置 - 所有日期参数可自定义
    """
    
    @staticmethod
    def trigger_workflow(
        db: Session,
        event_type: str,
        entity_type: str,
        entity_id: int,
        user_id: int,
        context: Dict = None
    ):
        """
        触发工作流
        
        Args:
            event_type: 事件类型 (created/updated/deleted/status_changed)
            entity_type: 实体类型 (customer/opportunity/contract/quotation)
            entity_id: 实体ID
            user_id: 操作用户ID
            context: 额外上下文数据
        """
        handlers = {
            ('created', 'quotation'): SmartWorkflowEngine._handle_quotation_created,
            ('updated', 'quotation'): SmartWorkflowEngine._handle_quotation_updated,
            ('created', 'contract'): SmartWorkflowEngine._handle_contract_created,
            ('updated', 'contract'): SmartWorkflowEngine._handle_contract_status_changed,
            ('created', 'customer'): SmartWorkflowEngine._handle_customer_created,
            ('updated', 'customer'): SmartWorkflowEngine._handle_customer_followup_overdue,
            ('created', 'opportunity'): SmartWorkflowEngine._handle_opportunity_created,
            ('updated', 'opportunity'): SmartWorkflowEngine._handle_opportunity_stage_changed,
        }
        
        handler_key = (event_type, entity_type)
        handler = handlers.get(handler_key)
        
        if handler:
            try:
                handler(db, entity_id, user_id, context or {})
            except Exception as e:
                logger.error(f"工作流执行失败: {e}", exc_info=True)
                SmartWorkflowEngine._log_workflow_execution(
                    db, event_type, entity_type, entity_id, user_id, False, str(e)
                )
        else:
            logger.debug(f"未注册的工作流事件: {event_type} - {entity_type}")
    
    @staticmethod
    def _handle_quotation_created(db: Session, quotation_id: int, user_id: int, context: Dict):
        """报价单创建后的智能处理"""
        from app.models import Quotation, Customer
        
        quotation = db.query(Quotation).filter(Quotation.id == quotation_id).first()
        if not quotation:
            return
        
        followup_days = WorkflowConfigService.get_config(db, 'quotation_followup_days', 3)
        
        SmartWorkflowEngine._create_smart_reminder(
            db,
            reminder_type="follow_up_quotation",
            title=f"报价单待确认跟进 - {quotation.quotation_no}",
            content=f"报价单 {quotation.quotation_no} 已发送{followup_days}天，请确认客户是否收到并跟进。",
            remind_user_id=user_id,
            related_id=quotation_id,
            related_type="quotation",
            remind_after_days=followup_days,
            priority="medium"
        )
        
        if quotation.final_amount and quotation.final_amount > 100000:
            SmartWorkflowEngine._create_smart_reminder(
                db,
                reminder_type="approval_needed",
                title=f"大额报价需关注 - ¥{quotation.final_amount:,.0f}",
                content=f"有一笔大额报价单 ¥{quotation.final_amount:,.0f}，请重点跟进。",
                remind_user_id=user_id,
                related_id=quotation_id,
                related_type="quotation",
                remind_after_days=1,
                priority="high"
            )
        
        if quotation.customer_id:
            customer = db.query(Customer).filter(Customer.id == quotation.customer_id).first()
            if customer:
                customer.last_follow_time = datetime.now()
        
        SmartWorkflowEngine._log_workflow_execution(
            db, "quotation_created", "quotation", quotation_id, user_id, True
        )
    
    @staticmethod
    def _handle_quotation_updated(db: Session, quotation_id: int, user_id: int, context: Dict):
        """报价单更新后的处理"""
        from app.models import Quotation
        
        quotation = db.query(Quotation).filter(Quotation.id == quotation_id).first()
        if not quotation:
            return
        
        if context.get('status_changed_to') == 2 and quotation.status == 2:
            SmartWorkflowEngine._log_workflow_execution(
                db, "quotation_accepted_suggestion", "quotation", quotation_id, user_id, True,
                suggestion="建议创建合同"
            )
    
    @staticmethod
    def _handle_contract_created(db: Session, contract_id: int, user_id: int, context: Dict):
        """合同创建后的智能处理"""
        from app.models import Contract, Customer
        
        contract = db.query(Contract).filter(Contract.id == contract_id).first()
        if not contract:
            return
        
        if WorkflowConfigService.get_config(db, 'auto_create_delivery', 'true') == 'true':
            SmartWorkflowEngine._create_delivery_with_phases(db, contract, user_id)
        
        if WorkflowConfigService.get_config(db, 'auto_create_followup', 'true') == 'true':
            SmartWorkflowEngine._create_followup_schedule(db, contract, user_id)
        
        if contract.end_date and WorkflowConfigService.get_config(db, 'auto_create_renewal', 'true') == 'true':
            SmartWorkflowEngine._create_renewal_plan(db, contract, user_id)
        
        payment_threshold = float(WorkflowConfigService.get_config(db, 'payment_threshold', 50000))
        if contract.total_amount and contract.total_amount > payment_threshold:
            if WorkflowConfigService.get_config(db, 'auto_create_payment_plan', 'true') == 'true':
                SmartWorkflowEngine._create_payment_plan(db, contract, user_id)
        
        SmartWorkflowEngine._create_notification(
            db,
            notification_type="success",
            title="🎉 新合同签订！",
            content=f"恭喜！合同 {contract.contract_no} 已创建，合同金额 ¥{contract.total_amount:,.0f}",
            user_id=user_id
        )
        
        if contract.customer_id:
            SmartWorkflowEngine._update_customer_health_score(db, contract.customer_id, "contract_signed")
        
        SmartWorkflowEngine._log_workflow_execution(
            db, "contract_created_workflow", "contract", contract_id, user_id, True,
            details=f"创建了交付、回访、续费、付款计划"
        )
    
    @staticmethod
    def _handle_contract_status_changed(db: Session, contract_id: int, user_id: int, context: Dict):
        """合同状态变更处理"""
        from app.models import Contract
        
        contract = db.query(Contract).filter(Contract.id == contract_id).first()
        if not contract:
            return
        
        new_status = context.get('new_status')
        
        if new_status == 2:
            if contract.customer_id:
                SmartWorkflowEngine._update_customer_health_score(db, contract.customer_id, "delivery_completed")
            
            SmartWorkflowEngine._create_satisfaction_survey_invite(db, contract, user_id)
            SmartWorkflowEngine._check_renewal_opportunity(db, contract, user_id)
        
        elif new_status == 4:
            if contract.customer_id:
                SmartWorkflowEngine._trigger_churn_warning(db, contract.customer_id, user_id)
    
    @staticmethod
    def _handle_customer_created(db: Session, customer_id: int, user_id: int, context: Dict):
        """新客户创建后的智能处理"""
        from app.models import Customer
        
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            return
        
        first_followup_days = int(WorkflowConfigService.get_config(db, 'first_followup_days', 7))
        
        SmartWorkflowEngine._create_smart_reminder(
            db,
            reminder_type="first_followup",
            title=f"新客户首次跟进 - {customer.company_name}",
            content=f"新客户 {customer.company_name} 已录入，建议{first_followup_days}天内进行首次电话拜访。",
            remind_user_id=user_id,
            related_id=customer_id,
            related_type="customer",
            remind_after_days=first_followup_days,
            priority="high"
        )
        
        SmartWorkflowEngine._create_checklist(
            db,
            entity_type="customer",
            entity_id=customer_id,
            user_id=user_id,
            items=[
                {"text": "完善客户基本信息（联系人、电话、地址）", "priority": "high"},
                {"text": "添加客户背景信息（行业、规模、成立时间）", "priority": "medium"},
                {"text": "记录首次沟通内容", "priority": "medium"},
                {"text": "设置客户等级和标签", "priority": "low"},
            ]
        )
    
    @staticmethod
    def _handle_customer_followup_overdue(db: Session, customer_id: int, user_id: int, context: Dict):
        """客户跟进逾期处理"""
        from app.models import Customer
        
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            return
        
        warning_days = int(WorkflowConfigService.get_config(db, 'followup_overdue_warning_days', 7))
        critical_days = int(WorkflowConfigService.get_config(db, 'followup_overdue_critical_days', 14))
        churn_days = int(WorkflowConfigService.get_config(db, 'followup_overdue_churn_days', 30))
        
        if customer.last_follow_time:
            days_since = (datetime.now() - customer.last_follow_time).days
            
            if days_since >= churn_days:
                priority = "critical"
                title = f"🚨 客户失联警告 - {customer.company_name}"
                content = f"客户 {customer.company_name} 已{days_since}天未跟进，可能流失风险！"
            elif days_since >= critical_days:
                priority = "high"
                title = f"⚠️ 客户跟进提醒 - {customer.company_name}"
                content = f"客户 {customer.company_name} 已{days_since}天未跟进，请尽快联系。"
            elif days_since >= warning_days:
                priority = "medium"
                title = f"📅 客户跟进提示 - {customer.company_name}"
                content = f"客户 {customer.company_name} 已{days_since}天未跟进，建议本周联系。"
            else:
                return
            
            SmartWorkflowEngine._create_smart_reminder(
                db,
                reminder_type="followup_overdue",
                title=title,
                content=content,
                remind_user_id=user_id,
                related_id=customer_id,
                related_type="customer",
                remind_after_days=0,
                priority=priority
            )
    
    @staticmethod
    def _handle_opportunity_created(db: Session, opp_id: int, user_id: int, context: Dict):
        """商机创建后的智能处理"""
        from app.models import Opportunity
        
        opportunity = db.query(Opportunity).filter(Opportunity.id == opp_id).first()
        if not opportunity:
            return
        
        stage_reminder_days = {
            "初步接触": 3,
            "需求确认": 5,
            "方案报价": 7,
            "商务谈判": 5,
            "合同审核": 3,
        }
        days = stage_reminder_days.get(opportunity.stage, 7)
        
        SmartWorkflowEngine._create_smart_reminder(
            db,
            reminder_type="opportunity_followup",
            title=f"商机跟进 - {opportunity.name}",
            content=f"商机「{opportunity.name}」当前阶段：{opportunity.stage}，请在{days}天内跟进。",
            remind_user_id=user_id,
            related_id=opp_id,
            related_type="opportunity",
            remind_after_days=days,
            priority="medium"
        )
        
        if opportunity.amount and opportunity.amount > 500000:
            SmartWorkflowEngine._create_notification(
                db,
                notification_type="warning",
                title=f"大额商机关注 - ¥{opportunity.amount:,.0f}",
                content=f"发现大额商机「{opportunity.name}」，金额 ¥{opportunity.amount:,.0f}，请重点跟进。",
                user_id=user_id
            )
    
    @staticmethod
    def _handle_opportunity_stage_changed(db: Session, opp_id: int, user_id: int, context: Dict):
        """商机阶段变更处理"""
        from app.models import Opportunity
        
        opportunity = db.query(Opportunity).filter(Opportunity.id == opp_id).first()
        if not opportunity:
            return
        
        old_stage = context.get('old_stage')
        new_stage = opportunity.stage
        
        stage_advice = {
            "初步接触": "建议发送公司介绍和产品资料",
            "需求确认": "建议安排电话/视频会议深入了解需求",
            "方案报价": "建议发送详细方案并安排演示",
            "商务谈判": "建议准备商务条款并申请必要折扣",
            "合同审核": "恭喜即将成交！请准备合同并跟进签署",
        }
        
        advice = stage_advice.get(new_stage, "")
        
        if advice:
            SmartWorkflowEngine._create_notification(
                db,
                notification_type="info",
                title=f"💡 商机阶段推进 - {new_stage}",
                content=f"商机「{opportunity.name}」已推进至「{new_stage}」。{advice}",
                user_id=user_id
            )
        
        from app.services.intelligence_service import OpportunityIntelligenceService
        try:
            ai_score = OpportunityIntelligenceService.calculate_ai_win_score(db, opportunity)
            opportunity.ai_win_score = ai_score
            opportunity.risk_level = OpportunityIntelligenceService.assess_risk_level(ai_score)
        except Exception as e:
            logger.warning(f"AI赢率评分失败: {e}")
        
        stagnant_days = int(WorkflowConfigService.get_config(db, 'opportunity_stage_stagnant_days', 21))
        if hasattr(opportunity, 'days_in_stage') and opportunity.days_in_stage:
            if opportunity.days_in_stage > stagnant_days:
                SmartWorkflowEngine._create_smart_reminder(
                    db,
                    reminder_type="opportunity_stagnant",
                    title=f"⚠️ 商机停滞预警 - {opportunity.name}",
                    content=f"商机「{opportunity.name}」在「{new_stage}」阶段已停留{opportunity.days_in_stage}天，请关注。",
                    remind_user_id=user_id,
                    related_id=opp_id,
                    related_type="opportunity",
                    remind_after_days=0,
                    priority="high"
                )
    
    @staticmethod
    def _create_smart_reminder(
        db: Session,
        reminder_type: str,
        title: str,
        content: str,
        remind_user_id: int,
        related_id: int,
        related_type: str,
        remind_after_days: int = 0,
        priority: str = "medium"
    ):
        """创建智能提醒"""
        from app.models import Reminder
        
        remind_time = datetime.now() + timedelta(days=remind_after_days)
        
        reminder = Reminder(
            title=title,
            content=content,
            reminder_time=remind_time,
            reminder_type=reminder_type,
            related_id=related_id,
            related_type=related_type,
            owner_id=remind_user_id,
            status=0,
            priority=priority
        )
        db.add(reminder)
        db.commit()
        
        logger.info(f"创建智能提醒: {title}")
        return reminder
    
    @staticmethod
    def _create_notification(
        db: Session,
        notification_type: str,
        title: str,
        content: str,
        user_id: int
    ):
        """创建站内通知"""
        from app.models import Notification
        
        notification = Notification(
            user_id=user_id,
            title=title,
            content=content,
            notification_type=notification_type,
            is_read=0
        )
        db.add(notification)
        db.commit()
    
    @staticmethod
    def _create_delivery_with_phases(db: Session, contract, user_id: int):
        """智能创建交付计划（带标准阶段，从配置读取）"""
        from app.models import Delivery, DeliveryPhase
        
        delivery_type = WorkflowConfigService.get_config(db, 'default_delivery_type', '软件交付')
        template = WorkflowConfigService.get_delivery_template(db)
        
        if template and template.get('phases'):
            phases_config = json.loads(template['phases']) if isinstance(template['phases'], str) else template['phases']
        else:
            phases_config = [
                {"name": "需求调研", "days_from_start": 0, "duration": 7},
                {"name": "方案设计", "days_from_start": 7, "duration": 10},
                {"name": "开发/配置", "days_from_start": 17, "duration": 30},
                {"name": "测试验证", "days_from_start": 47, "duration": 10},
                {"name": "部署上线", "days_from_start": 57, "duration": 5},
                {"name": "培训交付", "days_from_start": 62, "duration": 3},
            ]
        
        delivery = Delivery(
            delivery_no=f"D{ datetime.now().strftime('%Y%m%d%H%M%S')}",
            contract_id=contract.id,
            customer_id=contract.customer_id,
            delivery_type=delivery_type,
            delivery_date=contract.start_date + timedelta(days=7) if contract.start_date else datetime.now().date() + timedelta(days=7),
            status=0,
            owner_id=user_id,
            remark=f"智能创建：使用模板「{template.get('template_name', '默认') if template else '默认'}」"
        )
        db.add(delivery)
        db.flush()
        
        start_date = contract.start_date or datetime.now().date()
        current_days = 0
        
        for i, phase in enumerate(phases_config):
            phase_record = DeliveryPhase(
                delivery_id=delivery.id,
                phase_name=phase["name"],
                phase_order=i + 1,
                phase_type="milestone",
                plan_start_date=start_date + timedelta(days=current_days),
                plan_end_date=start_date + timedelta(days=current_days + phase.get("duration", 7)),
                status=0,
                manager_id=user_id,
                description=phase.get("description", f"标准{phase['name']}阶段")
            )
            db.add(phase_record)
            current_days += phase.get("duration", 7)
        
        db.commit()
        logger.info(f"为合同 {contract.contract_no} 创建了交付计划（{len(phases_config)}个阶段）")
        return delivery
    
    @staticmethod
    def _create_followup_schedule(db: Session, contract, user_id: int):
        """智能创建回访计划（从配置读取）"""
        from app.models import FollowUp
        
        start_date = datetime.now()
        
        followup_templates = WorkflowConfigService.get_followup_template(db)
        
        if followup_templates:
            first_followup_days = int(WorkflowConfigService.get_config(db, 'first_followup_days', 7))
            periodic_followup_days = int(WorkflowConfigService.get_config(db, 'periodic_followup_days', 30))
            
            followup_schedule = followup_templates[0].get('followup_schedule', [])
            if isinstance(followup_schedule, str):
                followup_schedule = json.loads(followup_schedule)
        else:
            first_followup_days = int(WorkflowConfigService.get_config(db, 'first_followup_days', 7))
            periodic_followup_days = int(WorkflowConfigService.get_config(db, 'periodic_followup_days', 30))
            followup_schedule = [
                {"days_after": first_followup_days, "type": "首次回访", "content": "确认产品使用情况，了解基本需求"},
                {"days_after": periodic_followup_days, "type": "使用回访", "content": "深入了解使用体验，收集改进建议"},
                {"days_after": 90, "type": "季度回访", "content": "全面满意度调查，续费意向探查"},
            ]
        
        for schedule in followup_schedule:
            followup = FollowUp(
                customer_id=contract.customer_id,
                contract_id=contract.id,
                follow_type=schedule["type"],
                follow_time=start_date + timedelta(days=schedule["days_after"]),
                follow_person=user_id,
                content=schedule["content"],
                status=0,
                remark="智能创建的回访计划"
            )
            db.add(followup)
        
        db.commit()
        logger.info(f"为合同 {contract.contract_no} 创建了{len(followup_schedule)}次回访计划")
    
    @staticmethod
    def _create_renewal_plan(db: Session, contract, user_id: int):
        """智能创建续费计划（从配置读取）"""
        from app.models import Renewal, Reminder
        
        if not contract.end_date:
            return
        
        renewal_start_days = int(WorkflowConfigService.get_config(db, 'renewal_start_days', 60))
        critical_warning_days = int(WorkflowConfigService.get_config(db, 'critical_warning_days', 15))
        
        renewal_start = contract.end_date - timedelta(days=renewal_start_days)
        
        if renewal_start > datetime.now().date():
            renewal = Renewal(
                contract_id=contract.id,
                customer_id=contract.customer_id,
                renewal_amount=contract.total_amount,
                renewal_start_date=contract.end_date,
                renewal_end_date=contract.end_date + timedelta(days=365),
                reminder_date=renewal_start,
                status=0,
                owner_id=user_id,
                remark="智能创建的续费计划"
            )
            db.add(renewal)
            db.flush()
            
            reminder_schedule = [
                {"days_before": renewal_start_days, "title": "📋 续费评估启动", "content": "建议开始评估客户续费意向", "priority": "medium"},
                {"days_before": 45 if renewal_start_days > 45 else renewal_start_days - 15, "title": "📞 续费洽谈", "content": "建议与客户沟通续费事宜", "priority": "medium"},
                {"days_before": 30, "title": "📝 续费方案", "content": "请准备续费方案和报价", "priority": "high"},
                {"days_before": 15, "title": "⚠️ 续费紧迫", "content": "合同即将到期，请加快续费进度", "priority": "high"},
                {"days_before": 7, "title": "🚨 紧急续费", "content": "合同即将到期，请立即处理！", "priority": "critical"},
            ]
            
            for schedule in reminder_schedule:
                if schedule["days_before"] > renewal_start_days:
                    continue
                remind_date = contract.end_date - timedelta(days=schedule["days_before"])
                if remind_date > datetime.now().date():
                    reminder = Reminder(
                        title=schedule["title"],
                        content=schedule["content"],
                        reminder_time=datetime.combine(remind_date, datetime.min.time()),
                        reminder_type="renewal",
                        related_id=renewal.id,
                        related_type="renewal",
                        owner_id=user_id,
                        status=0,
                        priority=schedule["priority"]
                    )
                    db.add(reminder)
            
            db.commit()
            logger.info(f"为合同 {contract.contract_no} 创建了续费计划和提醒")
    
    @staticmethod
    def _create_payment_plan(db: Session, contract, user_id: int):
        """智能创建分期付款计划（从配置读取）"""
        from app.models import ContractPaymentPlan
        from app.models.workflow_config import PaymentPlanTemplate
        
        amount = contract.total_amount or 0
        start_date = contract.start_date or datetime.now().date()
        
        template = db.query(PaymentPlanTemplate).filter(
            PaymentPlanTemplate.is_active == True,
            PaymentPlanTemplate.min_amount <= amount,
            (PaymentPlanTemplate.max_amount == None) | (PaymentPlanTemplate.max_amount >= amount)
        ).order_by(PaymentPlanTemplate.is_default.desc()).first()
        
        if template:
            installments_data = json.loads(template.installments) if isinstance(template.installments, str) else template.installments
        else:
            if amount >= 500000:
                installments_data = [
                    {"no": 1, "percentage": 0.30, "condition": "合同签署后"},
                    {"no": 2, "percentage": 0.30, "condition": "系统上线后"},
                    {"no": 3, "percentage": 0.30, "condition": "验收通过后"},
                    {"no": 4, "percentage": 0.10, "condition": "质保期满后"},
                ]
            elif amount >= 200000:
                installments_data = [
                    {"no": 1, "percentage": 0.50, "condition": "合同签署后"},
                    {"no": 2, "percentage": 0.50, "condition": "验收通过后"},
                ]
            else:
                installments_data = [
                    {"no": 1, "percentage": 1.0, "condition": "合同签署后"},
                ]
        
        if contract.end_date and contract.start_date:
            contract_days = (contract.end_date - contract.start_date).days
        else:
            contract_days = 365
        
        cumulative_percentage = 0
        for inst in installments_data:
            cumulative_percentage += inst["percentage"]
            plan_date = start_date + timedelta(days=int(contract_days * cumulative_percentage) - int(contract_days * inst["percentage"]))
            
            payment_plan = ContractPaymentPlan(
                contract_id=contract.id,
                installment_no=inst["no"],
                plan_amount=amount * inst["percentage"],
                plan_date=plan_date,
                percentage=inst["percentage"] * 100,
                payment_condition=inst["condition"],
                invoice_required=1,
                status=0
            )
            db.add(payment_plan)
        
        db.commit()
        logger.info(f"为合同 {contract.contract_no} 创建了{len(installments_data)}期付款计划")
    
    @staticmethod
    def _create_satisfaction_survey_invite(db: Session, contract, user_id: int):
        """创建满意度调查邀请"""
        from app.models import FollowUp
        
        survey = FollowUp(
            customer_id=contract.customer_id,
            contract_id=contract.id,
            follow_type="满意度调查",
            follow_time=datetime.now() + timedelta(days=7),
            follow_person=user_id,
            content="客户满意度调查回访",
            status=0,
            remark="智能创建：验收后满意度调查"
        )
        db.add(survey)
        db.commit()
    
    @staticmethod
    def _check_renewal_opportunity(db: Session, contract, user_id: int):
        """检查是否有续费机会"""
        from app.models import Contract as C
        
        other_contracts = db.query(C).filter(
            C.customer_id == contract.customer_id,
            C.id != contract.id,
            C.status == 1
        ).count()
        
        if other_contracts == 0:
            SmartWorkflowEngine._create_notification(
                db,
                notification_type="info",
                title="📌 续费关注",
                content=f"客户目前仅有这一个执行中合同，续费成功后将成为长期客户。",
                user_id=user_id
            )
    
    @staticmethod
    def _trigger_churn_warning(db: Session, customer_id: int, user_id: int):
        """触发流失预警"""
        from app.models import Customer
        
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            return
        
        customer.risk_level = "high"
        
        SmartWorkflowEngine._create_smart_reminder(
            db,
            reminder_type="churn_warning",
            title=f"🚨 客户流失预警 - {customer.company_name}",
            content=f"客户 {customer.company_name} 的合同已终止，存在流失风险！请立即跟进挽留。",
            remind_user_id=user_id,
            related_id=customer_id,
            related_type="customer",
            remind_after_days=0,
            priority="critical"
        )
        
        SmartWorkflowEngine._create_notification(
            db,
            notification_type="error",
            title=f"🚨 客户流失预警",
            content=f"客户 {customer.company_name} 合同已终止，请关注是否需要挽留措施。",
            user_id=1
        )
        
        db.commit()
    
    @staticmethod
    def _update_customer_health_score(db: Session, customer_id: int, event_type: str):
        """更新客户健康度评分"""
        try:
            from app.services.intelligence_service import CustomerHealthAnalyzer
            from app.models import CustomerHealthScore
            
            health_data = CustomerHealthAnalyzer.calculate_health_score(db, customer_id)
            
            health_score = db.query(CustomerHealthScore).filter(
                CustomerHealthScore.customer_id == customer_id
            ).first()
            
            if health_score:
                health_score.score_date = datetime.now().date()
                health_score.engagement_score = health_data.get('engagement', 70)
                health_score.satisfaction_score = health_data.get('satisfaction', 70)
                health_score.overall_health_score = health_data.get('overall', 70)
                health_score.health_grade = health_data.get('grade', 'C')
            else:
                health_score = CustomerHealthScore(
                    customer_id=customer_id,
                    score_date=datetime.now().date(),
                    engagement_score=health_data.get('engagement', 70),
                    satisfaction_score=health_data.get('satisfaction', 70),
                    overall_health_score=health_data.get('overall', 70),
                    health_grade=health_data.get('grade', 'C')
                )
                db.add(health_score)
            
            db.commit()
            logger.info(f"更新客户 {customer_id} 健康度评分: {health_data.get('overall', 70)}")
            
        except Exception as e:
            logger.warning(f"更新健康度失败: {e}")
    
    @staticmethod
    def _create_checklist(
        db: Session,
        entity_type: str,
        entity_id: int,
        user_id: int,
        items: List[Dict]
    ):
        """创建待办清单"""
        from app.models import Reminder
        
        for item in items:
            reminder = Reminder(
                title=f"✅ 待办：{item['text']}",
                content=f"请尽快完成此事项以完善客户档案。",
                reminder_time=datetime.now() + timedelta(days=7),
                reminder_type="checklist",
                related_id=entity_id,
                related_type=entity_type,
                owner_id=user_id,
                status=0,
                priority=item.get('priority', 'medium')
            )
            db.add(reminder)
        
        db.commit()
    
    @staticmethod
    def _log_workflow_execution(
        db: Session,
        workflow_type: str,
        entity_type: str,
        entity_id: int,
        user_id: int,
        success: bool,
        message: str = "",
        details: str = ""
    ):
        """记录工作流执行日志"""
        try:
            from app.models.enhanced_logs import WorkflowExecutionLog
            
            log = WorkflowExecutionLog(
                workflow_type=workflow_type,
                entity_type=entity_type,
                entity_id=entity_id,
                user_id=user_id,
                status="success" if success else "failed",
                message=message,
                details=details,
                executed_at=datetime.now()
            )
            db.add(log)
            db.commit()
        except Exception as e:
            logger.error(f"记录工作流日志失败: {e}")


class BusinessRecommendationEngine:
    """
    业务推荐引擎
    
    基于AI分析，推荐下一个最佳行动
    """
    
    @staticmethod
    def get_next_best_action(
        db: Session,
        entity_type: str,
        entity_id: int,
        user_id: int
    ) -> Dict:
        """获取下一个最佳行动建议"""
        recommendations = []
        
        if entity_type == "customer":
            recommendations = BusinessRecommendationEngine._recommend_for_customer(db, entity_id)
        elif entity_type == "opportunity":
            recommendations = BusinessRecommendationEngine._recommend_for_opportunity(db, entity_id)
        elif entity_type == "contract":
            recommendations = BusinessRecommendationEngine._recommend_for_contract(db, entity_id)
        
        return {
            "code": 200,
            "message": "success",
            "data": {
                "recommendations": recommendations,
                "total": len(recommendations)
            }
        }
    
    @staticmethod
    def _recommend_for_customer(db: Session, customer_id: int) -> List[Dict]:
        """客户推荐"""
        from app.models import Customer, Contract, FollowUp, Renewal
        
        recommendations = []
        
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            return recommendations
        
        warning_days = int(WorkflowConfigService.get_config(db, 'followup_overdue_warning_days', 7))
        
        if customer.last_follow_time:
            days_since = (datetime.now() - customer.last_follow_time).days
            if days_since > warning_days:
                recommendations.append({
                    "type": "follow_up",
                    "title": "📞 建议跟进",
                    "description": f"该客户已{days_since}天未跟进",
                    "priority": "high" if days_since > 14 else "medium",
                    "action": "create_followup",
                    "params": {"customer_id": customer_id}
                })
        
        expiring = db.query(Contract).filter(
            Contract.customer_id == customer_id,
            Contract.end_date <= datetime.now().date() + timedelta(days=90),
            Contract.end_date >= datetime.now().date(),
            Contract.status == 1
        ).first()
        
        if expiring:
            recommendations.append({
                "type": "renewal",
                "title": "🔄 续费提醒",
                "description": f"合同 {expiring.contract_no} 将在{(expiring.end_date - datetime.now().date()).days}天后到期",
                "priority": "high",
                "action": "view_renewal",
                "params": {"contract_id": expiring.id}
            })
        
        if customer.level in ['A', 'B']:
            recommendations.append({
                "type": "create_opportunity",
                "title": "💰 创建商机",
                "description": "A级/B级客户适合创建新商机",
                "priority": "medium",
                "action": "create_opportunity",
                "params": {"customer_id": customer_id}
            })
        
        return recommendations
    
    @staticmethod
    def _recommend_for_opportunity(db: Session, opp_id: int) -> List[Dict]:
        """商机推荐"""
        from app.models import Opportunity
        
        recommendations = []
        
        opportunity = db.query(Opportunity).filter(Opportunity.id == opp_id).first()
        if not opportunity:
            return recommendations
        
        stage_actions = {
            "初步接触": "发送公司介绍和产品资料",
            "需求确认": "安排需求沟通会议",
            "方案报价": "发送详细方案并安排演示",
            "商务谈判": "准备商务条款，申请折扣授权",
            "合同审核": "准备合同，跟进签署流程"
        }
        
        action = stage_actions.get(opportunity.stage, "")
        if action:
            recommendations.append({
                "type": "stage_action",
                "title": f"💡 {opportunity.stage} - 建议行动",
                "description": action,
                "priority": "high",
                "action": "log_activity",
                "params": {"opportunity_id": opp_id}
            })
        
        stagnant_days = int(WorkflowConfigService.get_config(db, 'opportunity_stage_stagnant_days', 21))
        if hasattr(opportunity, 'days_in_stage') and opportunity.days_in_stage > stagnant_days:
            recommendations.append({
                "type": "attention",
                "title": "⚠️ 商机停滞",
                "description": f"该商机在当前阶段已停留{opportunity.days_in_stage}天",
                "priority": "high",
                "action": "review_opportunity",
                "params": {"opportunity_id": opp_id}
            })
        
        if opportunity.stage in ["需求确认", "方案报价"]:
            recommendations.append({
                "type": "create_quotation",
                "title": "📝 创建报价",
                "description": "当前阶段适合创建详细报价单",
                "priority": "medium",
                "action": "create_quotation",
                "params": {"opportunity_id": opp_id}
            })
        
        return recommendations
    
    @staticmethod
    def _recommend_for_contract(db: Session, contract_id: int) -> List[Dict]:
        """合同推荐"""
        from app.models import Contract, Delivery
        
        recommendations = []
        
        contract = db.query(Contract).filter(Contract.id == contract_id).first()
        if not contract:
            return recommendations
        
        delivery = db.query(Delivery).filter(Delivery.contract_id == contract_id).first()
        if delivery and delivery.status != 2:
            recommendations.append({
                "type": "delivery",
                "title": "🚚 交付进度",
                "description": f"当前交付进度: {delivery.status}",
                "priority": "medium",
                "action": "view_delivery",
                "params": {"delivery_id": delivery.id}
            })
        
        if contract.status == 1:
            recommendations.append({
                "type": "payment",
                "title": "💰 回款管理",
                "description": "检查付款计划执行情况",
                "priority": "medium",
                "action": "view_payments",
                "params": {"contract_id": contract_id}
            })
        
        return recommendations
