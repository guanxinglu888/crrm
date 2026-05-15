from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models import Contract, Delivery, FollowUp, Renewal, Reminder, Opportunity, Lead, Customer

def create_contract_from_quotation(db: Session, quotation, user_id: int):
    """报价接受后自动创建合同"""
    contract = Contract(
        contract_no=f"C{datetime.now().strftime('%Y%m%d%H%M%S')}",
        contract_name=f"合同-{quotation.quotation_no}",
        customer_id=quotation.customer_id,
        quotation_id=quotation.id,
        opportunity_id=quotation.opportunity_id,
        total_amount=quotation.final_amount,
        start_date=datetime.now().date(),
        status=1,
        owner_id=user_id,
        remark="由报价单自动生成"
    )
    db.add(contract)
    db.flush()
    
    # 自动创建交付记录
    create_delivery_from_contract(db, contract, user_id)
    
    # 自动创建回访计划
    create_followup_plan(db, contract, user_id)
    
    return contract


def create_delivery_from_contract(db: Session, contract, user_id: int):
    """合同签订后自动创建交付记录"""
    delivery = Delivery(
        delivery_no=f"D{datetime.now().strftime('%Y%m%d%H%M%S')}",
        contract_id=contract.id,
        customer_id=contract.customer_id,
        delivery_type="软件交付",
        delivery_date=datetime.now().date() + timedelta(days=7),
        status=0,
        owner_id=user_id,
        remark="自动创建"
    )
    db.add(delivery)
    return delivery


def create_followup_plan(db: Session, contract, user_id: int):
    """合同签订后自动创建回访计划"""
    followup = FollowUp(
        customer_id=contract.customer_id,
        contract_id=contract.id,
        follow_type="电话",
        follow_time=datetime.now() + timedelta(days=30),
        follow_person=user_id,
        content="首次回访-了解产品使用情况",
        next_follow_time=datetime.now() + timedelta(days=90),
        status=0,
        remark="自动创建回访计划"
    )
    db.add(followup)
    return followup


def create_renewal_reminder(db: Session, contract, user_id: int):
    """合同到期前自动创建续费提醒"""
    if contract.end_date:
        reminder_date = contract.end_date - timedelta(days=60)
        renewal = Renewal(
            contract_id=contract.id,
            customer_id=contract.customer_id,
            renewal_amount=contract.total_amount,
            renewal_start_date=contract.end_date,
            renewal_end_date=contract.end_date + timedelta(days=365),
            reminder_date=reminder_date,
            status=0,
            owner_id=user_id,
            remark="自动创建续费提醒"
        )
        db.add(renewal)
        
        # 创建日程提醒
        reminder = Reminder(
            title=f"合同续费提醒-{contract.contract_name}",
            content=f"合同 {contract.contract_name} 将于 {contract.end_date} 到期，请及时跟进续费",
            reminder_time=datetime.combine(reminder_date, datetime.min.time()),
            reminder_type="续费",
            related_id=renewal.id,
            related_type="renewal",
            owner_id=user_id,
            status=0
        )
        db.add(reminder)
        
        return renewal
    return None


def convert_lead_to_customer(db: Session, lead, user_id: int):
    """线索转化为客户"""
    customer = Customer(
        company_name=lead.company_name,
        contact_person=lead.contact_person,
        phone=lead.phone,
        email=lead.email,
        province=lead.province,
        city=lead.city,
        address=lead.address,
        industry=lead.industry,
        source=lead.source,
        level=lead.level,
        owner_id=user_id,
        status=1,
        create_by=user_id,
        remark=f"由线索转化而来: {lead.remark}"
    )
    db.add(customer)
    db.flush()
    
    lead.status = 2
    lead.convert_time = datetime.now()
    lead.customer_id = customer.id
    
    # 创建商机
    opportunity = Opportunity(
        name=f"{lead.company_name}-合作项目",
        customer_id=customer.id,
        stage="需求确认",
        probability=20,
        expected_close_date=datetime.now().date() + timedelta(days=30),
        owner_id=user_id,
        remark="线索转化自动创建",
        status=0
    )
    db.add(opportunity)
    
    return customer, opportunity


def create_contract_expiry_reminders(db: Session, contract, user_id: int):
    """合同到期提醒(30/15/7/1天)"""
    if not contract.end_date:
        return
    
    days = [30, 15, 7, 1]
    for day in days:
        reminder_date = contract.end_date - timedelta(days=day)
        if reminder_date >= datetime.now().date():
            reminder = Reminder(
                title=f"合同即将到期-{contract.contract_name}",
                content=f"合同 {contract.contract_name} 将在{day}天后到期({contract.end_date})",
                reminder_time=datetime.combine(reminder_date, datetime.min.time()),
                reminder_type="合同到期",
                related_id=contract.id,
                related_type="contract",
                owner_id=user_id,
                status=0
            )
            db.add(reminder)
