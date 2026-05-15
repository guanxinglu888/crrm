"""
增强的报表分析API
支持丰富的查询条件
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func, extract
from typing import Optional, List
from datetime import datetime, timedelta, date

from app.core.database import get_db
from app.core.security import get_current_user

router = APIRouter(prefix="/api/analytics", tags=["报表分析"])


def _build_date_filter(query, date_field, start_date, end_date):
    """构建日期过滤条件"""
    if start_date:
        query = query.filter(date_field >= start_date)
    if end_date:
        query = query.filter(date_field <= end_date)
    return query


def _filter_by_owner(query, model, role, user_id, owner_field='owner_id'):
    """根据角色过滤负责人"""
    if role == 'sales':
        return query.filter(getattr(model, owner_field) == user_id)
    return query


@router.get("/sales-funnel", response_model=dict)
def get_sales_funnel(
    start_date: Optional[str] = Query(None, description="开始日期 YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="结束日期 YYYY-MM-DD"),
    owner_id: Optional[int] = Query(None, description="负责人ID"),
    department: Optional[str] = Query(None, description="部门"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """销售漏斗分析 - 支持日期范围和负责人筛选"""
    from app.models import Lead, Opportunity, Contract, Quotation, Customer

    start_dt = datetime.strptime(start_date, "%Y-%m-%d") if start_date else None
    end_dt = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1) if end_date else None

    lead_query = db.query(Lead)
    opp_query = db.query(Opportunity)
    quotation_query = db.query(Quotation)
    contract_query = db.query(Contract)

    if current_user["role"] == "sales":
        lead_query = lead_query.filter(Lead.owner_id == current_user["id"])
        opp_query = opp_query.filter(Opportunity.owner_id == current_user["id"])
        quotation_query = quotation_query.filter(Quotation.owner_id == current_user["id"])
        contract_query = contract_query.filter(Contract.owner_id == current_user["id"])

    if start_dt:
        lead_query = lead_query.filter(Lead.create_time >= start_dt)
        opp_query = opp_query.filter(Opportunity.create_time >= start_dt)
        quotation_query = quotation_query.filter(Quotation.create_time >= start_dt)
        contract_query = contract_query.filter(Contract.create_time >= start_dt)

    if end_dt:
        lead_query = lead_query.filter(Lead.create_time < end_dt)
        opp_query = opp_query.filter(Opportunity.create_time < end_dt)
        quotation_query = quotation_query.filter(Quotation.create_time < end_dt)
        contract_query = contract_query.filter(Contract.create_time < end_dt)

    if owner_id:
        lead_query = lead_query.filter(Lead.owner_id == owner_id)
        opp_query = opp_query.filter(Opportunity.owner_id == owner_id)
        quotation_query = quotation_query.filter(Quotation.owner_id == owner_id)
        contract_query = contract_query.filter(Contract.owner_id == owner_id)

    funnel_data = {
        "leads": {
            "total": lead_query.count(),
            "new": lead_query.filter(Lead.status == 0).count(),
            "following": lead_query.filter(Lead.status == 1).count(),
            "converted": lead_query.filter(Lead.status == 2).count()
        },
        "opportunities": {
            "total": opp_query.count(),
            "qualifying": opp_query.filter(Opportunity.stage == "需求确认").count(),
            "proposing": opp_query.filter(Opportunity.stage == "方案报价").count(),
            "negotiating": opp_query.filter(Opportunity.stage == "商务谈判").count(),
            "won": opp_query.filter(Opportunity.status == 1).count(),
            "lost": opp_query.filter(Opportunity.status == 2).count(),
            "total_amount": float(opp_query.with_entities(func.sum(Opportunity.amount)).scalar() or 0),
            "weighted_amount": float(opp_query.with_entities(func.sum(Opportunity.probability * Opportunity.amount / 100)).scalar() or 0)
        },
        "quotations": {
            "total": quotation_query.count(),
            "draft": quotation_query.filter(Quotation.status == 0).count(),
            "sent": quotation_query.filter(Quotation.status == 1).count(),
            "accepted": quotation_query.filter(Quotation.status == 2).count(),
            "rejected": quotation_query.filter(Quotation.status == 3).count(),
            "total_amount": float(quotation_query.with_entities(func.sum(Quotation.total_amount)).scalar() or 0),
            "final_amount": float(quotation_query.filter(Quotation.status == 2).with_entities(func.sum(Quotation.final_amount)).scalar() or 0)
        },
        "contracts": {
            "total": contract_query.count(),
            "draft": contract_query.filter(Contract.status == 0).count(),
            "executing": contract_query.filter(Contract.status == 1).count(),
            "completed": contract_query.filter(Contract.status == 2).count(),
            "total_amount": float(contract_query.with_entities(func.sum(Contract.total_amount)).scalar() or 0),
            "paid_amount": float(contract_query.with_entities(func.sum(Contract.paid_amount)).scalar() or 0)
        }
    }

    return {"code": 200, "message": "success", "data": funnel_data}


@router.get("/customer-source", response_model=dict)
def get_customer_source_analysis(
    start_date: Optional[str] = Query(None, description="开始日期"),
    end_date: Optional[str] = Query(None, description="结束日期"),
    owner_id: Optional[int] = Query(None, description="负责人ID"),
    level: Optional[str] = Query(None, description="客户等级 A/B/C"),
    industry: Optional[str] = Query(None, description="所属行业"),
    region: Optional[str] = Query(None, description="地区"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """客户来源分析 - 支持多维度筛选"""
    from app.models import Customer

    query = db.query(Customer.source, func.count(Customer.id).label('count'))
    if current_user["role"] == "sales":
        query = query.filter(Customer.owner_id == current_user["id"])

    if start_date:
        query = query.filter(Customer.create_time >= datetime.strptime(start_date, "%Y-%m-%d"))
    if end_date:
        query = query.filter(Customer.create_time <= datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1))
    if owner_id:
        query = query.filter(Customer.owner_id == owner_id)
    if level:
        query = query.filter(Customer.level == level)
    if industry:
        query = query.filter(Customer.industry == industry)
    if region:
        query = query.filter(Customer.province == region)

    sources = query.group_by(Customer.source).all()

    data = [{"source": s[0] or "未知", "count": s[1]} for s in sources]

    return {"code": 200, "message": "success", "data": data}


@router.get("/product-sales", response_model=dict)
def get_product_sales_analysis(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    category: Optional[str] = Query(None, description="产品分类"),
    owner_id: Optional[int] = Query(None),
    sort_by: str = Query("amount", description="排序字段: amount/quantity"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """产品销量分析 - 支持分类和排序"""
    from app.models import QuotationItem, Quotation

    query = db.query(
        QuotationItem.product_name,
        QuotationItem.category,
        func.sum(QuotationItem.quantity).label('total_quantity'),
        func.sum(QuotationItem.subtotal).label('total_amount')
    ).join(Quotation, QuotationItem.quotation_id == Quotation.id)

    if current_user["role"] == "sales":
        query = query.filter(Quotation.owner_id == current_user["id"])

    if start_date:
        query = query.filter(Quotation.create_time >= datetime.strptime(start_date, "%Y-%m-%d"))
    if end_date:
        query = query.filter(Quotation.create_time <= datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1))
    if category:
        query = query.filter(QuotationItem.category == category)
    if owner_id:
        query = query.filter(Quotation.owner_id == owner_id)

    if sort_by == "quantity":
        query = query.group_by(QuotationItem.product_name, QuotationItem.category).order_by(func.sum(QuotationItem.quantity).desc())
    else:
        query = query.group_by(QuotationItem.product_name, QuotationItem.category).order_by(func.sum(QuotationItem.subtotal).desc())

    results = query.all()

    data = [
        {
            "product_name": r[0] or "未知产品",
            "category": r[1] or "未分类",
            "total_quantity": int(r[2] or 0),
            "total_amount": float(r[3] or 0)
        }
        for r in results
    ]

    return {"code": 200, "message": "success", "data": data}


@router.get("/monthly-trend", response_model=dict)
def get_monthly_trend(
    months: int = Query(12, description="查询月数"),
    year: Optional[int] = Query(None, description="指定年份"),
    owner_id: Optional[int] = Query(None),
    contract_type: Optional[str] = Query(None, description="合同类型"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """月度趋势分析 - 支持指定年份和合同类型"""
    from app.models import Contract, Customer

    query = db.query(
        extract('year', Contract.create_time).label('year'),
        extract('month', Contract.create_time).label('month'),
        func.count(Contract.id).label('contract_count'),
        func.sum(Contract.total_amount).label('total_amount'),
        func.sum(Contract.paid_amount).label('paid_amount')
    )

    if current_user["role"] == "sales":
        query = query.filter(Contract.owner_id == current_user["id"])

    if year:
        query = query.filter(extract('year', Contract.create_time) == year)
    if owner_id:
        query = query.filter(Contract.owner_id == owner_id)
    if contract_type:
        query = query.filter(Contract.contract_type == contract_type)

    results = query.group_by('year', 'month').order_by('year', 'month').limit(months).all()

    data = []
    for r in results:
        data.append({
            "year": int(r[0]),
            "month": int(r[1]),
            "contract_count": int(r[2] or 0),
            "total_amount": float(r[3] or 0),
            "paid_amount": float(r[4] or 0),
            "payment_rate": round(float(r[4] or 0) / float(r[3] or 1) * 100, 1)
        })

    return {"code": 200, "message": "success", "data": data}


@router.get("/sales-comparison", response_model=dict)
def get_sales_comparison(
    year: Optional[int] = Query(None),
    quarter: Optional[int] = Query(None, description="季度 1-4"),
    month: Optional[int] = Query(None, description="月份 1-12"),
    department: Optional[str] = Query(None, description="部门"),
    rank_by: str = Query("amount", description="排序: amount/contracts/customers"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """销售人员业绩对比 - 支持多种排名方式"""
    if current_user["role"] not in ["admin", "sales_manager"]:
        return {"code": 403, "message": "无权访问", "data": None}

    from app.models import User, Performance, Contract, Customer

    if year is None:
        year = datetime.now().year

    sales_users = db.query(User).filter(
        User.role.in_(["sales", "sales_manager"]),
        User.status == 1
    )

    if department:
        sales_users = sales_users.filter(User.department == department)

    sales_users = sales_users.all()

    data = []
    for user in sales_users:
        contract_query = db.query(Contract).filter(
            Contract.owner_id == user.id,
            extract('year', Contract.create_time) == year
        )

        if month:
            contract_query = contract_query.filter(extract('month', Contract.create_time) == month)
        elif quarter:
            month_start = (quarter - 1) * 3 + 1
            month_end = quarter * 3
            contract_query = contract_query.filter(
                extract('month', Contract.create_time) >= month_start,
                extract('month', Contract.create_time) <= month_end
            )

        contracts = contract_query.all()
        contract_count = len(contracts)
        contract_amount = sum(float(c.total_amount or 0) for c in contracts)
        paid_amount = sum(float(c.paid_amount or 0) for c in contracts)

        perf_query = db.query(Performance).filter(
            Performance.owner_id == user.id,
            Performance.year == year
        )
        if month is not None:
            perf_query = perf_query.filter(Performance.month == month)
        perf = perf_query.first()

        customer_count = db.query(Customer).filter(
            Customer.owner_id == user.id
        ).count() if month is None else db.query(Customer).filter(
            Customer.owner_id == user.id,
            extract('month', Customer.create_time) == month,
            extract('year', Customer.create_time) == year
        ).count()

        data.append({
            "user_id": user.id,
            "name": user.real_name or user.username,
            "department": user.department or "未分配",
            "target": float(perf.target_amount or 0) if perf else 0,
            "contract_amount": contract_amount,
            "paid_amount": paid_amount,
            "contract_count": contract_count,
            "customer_count": customer_count,
            "completion_rate": round(contract_amount / float(perf.target_amount or 1) * 100, 1) if perf and perf.target_amount else 0,
            "payment_rate": round(paid_amount / contract_amount * 100, 1) if contract_amount else 0
        })

    if rank_by == "contracts":
        data.sort(key=lambda x: x["contract_count"], reverse=True)
    elif rank_by == "customers":
        data.sort(key=lambda x: x["customer_count"], reverse=True)
    else:
        data.sort(key=lambda x: x["contract_amount"], reverse=True)

    return {"code": 200, "message": "success", "data": data}


@router.get("/conversion-rate", response_model=dict)
def get_conversion_rate(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    owner_id: Optional[int] = Query(None),
    group_by: str = Query("month", description="分组: month/quarter/owner"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """销售转化率分析 - 支持多种分组方式"""
    from app.models import Lead, Opportunity, Contract, Quotation

    start_dt = datetime.strptime(start_date, "%Y-%m-%d") if start_date else None
    end_dt = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1) if end_date else None

    if group_by == "owner":
        from app.models import User
        users = db.query(User).filter(User.role.in_(["sales", "sales_manager"])).all()

        data = []
        for user in users:
            lead_query = db.query(Lead).filter(Lead.owner_id == user.id)
            opp_query = db.query(Opportunity).filter(Opportunity.owner_id == user.id)
            quotation_query = db.query(Quotation).filter(Quotation.owner_id == user.id)
            contract_query = db.query(Contract).filter(Contract.owner_id == user.id)

            if start_dt:
                lead_query = lead_query.filter(Lead.create_time >= start_dt)
                opp_query = opp_query.filter(Opportunity.create_time >= start_dt)
                quotation_query = quotation_query.filter(Quotation.create_time >= start_dt)
                contract_query = contract_query.filter(Contract.create_time >= start_dt)
            if end_dt:
                lead_query = lead_query.filter(Lead.create_time < end_dt)
                opp_query = opp_query.filter(Opportunity.create_time < end_dt)
                quotation_query = quotation_query.filter(Quotation.create_time < end_dt)
                contract_query = contract_query.filter(Contract.create_time < end_dt)

            total_leads = lead_query.count()
            converted_leads = lead_query.filter(Lead.status == 2).count()
            total_opps = opp_query.count()
            won_opps = opp_query.filter(Opportunity.status == 1).count()
            total_quotations = quotation_query.count()
            accepted_quotations = quotation_query.filter(Quotation.status == 2).count()
            total_contracts = contract_query.count()

            data.append({
                "owner": user.real_name or user.username,
                "lead_to_opp": round(converted_leads / total_leads * 100, 1) if total_leads > 0 else 0,
                "opp_to_quotation": round(total_quotations / total_opps * 100, 1) if total_opps > 0 else 0,
                "quotation_to_contract": round(accepted_quotations / total_quotations * 100, 1) if total_quotations > 0 else 0,
                "overall": round(total_contracts / total_leads * 100, 1) if total_leads > 0 else 0
            })
    else:
        lead_query = db.query(Lead)
        opp_query = db.query(Opportunity)
        quotation_query = db.query(Quotation)
        contract_query = db.query(Contract)

        if current_user["role"] == "sales":
            lead_query = lead_query.filter(Lead.owner_id == current_user["id"])
            opp_query = opp_query.filter(Opportunity.owner_id == current_user["id"])
            quotation_query = quotation_query.filter(Quotation.owner_id == current_user["id"])
            contract_query = contract_query.filter(Contract.owner_id == current_user["id"])

        if start_dt:
            lead_query = lead_query.filter(Lead.create_time >= start_dt)
            opp_query = opp_query.filter(Opportunity.create_time >= start_dt)
            quotation_query = quotation_query.filter(Quotation.create_time >= start_dt)
            contract_query = contract_query.filter(Contract.create_time >= start_dt)
        if end_dt:
            lead_query = lead_query.filter(Lead.create_time < end_dt)
            opp_query = opp_query.filter(Opportunity.create_time < end_dt)
            quotation_query = quotation_query.filter(Quotation.create_time < end_dt)
            contract_query = contract_query.filter(Contract.create_time < end_dt)
        if owner_id:
            lead_query = lead_query.filter(Lead.owner_id == owner_id)
            opp_query = opp_query.filter(Opportunity.owner_id == owner_id)
            quotation_query = quotation_query.filter(Quotation.owner_id == owner_id)
            contract_query = contract_query.filter(Contract.owner_id == owner_id)

        total_leads = lead_query.count()
        converted_leads = lead_query.filter(Lead.status == 2).count()
        total_opps = opp_query.count()
        won_opps = opp_query.filter(Opportunity.status == 1).count()
        total_quotations = quotation_query.count()
        accepted_quotations = quotation_query.filter(Quotation.status == 2).count()
        total_contracts = contract_query.count()

        data = {
            "summary": {
                "total_leads": total_leads,
                "total_opportunities": total_opps,
                "total_quotations": total_quotations,
                "total_contracts": total_contracts
            },
            "rates": {
                "lead_to_opportunity": round(converted_leads / total_leads * 100, 1) if total_leads > 0 else 0,
                "opportunity_to_quotation": round(total_quotations / total_opps * 100, 1) if total_opps > 0 else 0,
                "quotation_to_contract": round(accepted_quotations / total_quotations * 100, 1) if total_quotations > 0 else 0,
                "lead_to_contract": round(total_contracts / total_leads * 100, 1) if total_leads > 0 else 0
            }
        }

    return {"code": 200, "message": "success", "data": data}


@router.get("/dashboard", response_model=dict)
def get_analytics_dashboard(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """分析仪表盘数据汇总"""
    from app.models import Customer, Lead, Opportunity, Contract
    from sqlalchemy import func

    customer_query = db.query(Customer)
    if current_user["role"] == "sales":
        customer_query = customer_query.filter(Customer.owner_id == current_user["id"])

    total_customers = customer_query.count()
    new_customers_this_month = customer_query.filter(
        extract('month', Customer.create_time) == datetime.now().month,
        extract('year', Customer.create_time) == datetime.now().year
    ).count()

    lead_query = db.query(Lead)
    if current_user["role"] == "sales":
        lead_query = lead_query.filter(Lead.owner_id == current_user["id"])

    total_leads = lead_query.count()
    converted_leads = lead_query.filter(Lead.status == 2).count()

    opp_query = db.query(Opportunity)
    if current_user["role"] == "sales":
        opp_query = opp_query.filter(Opportunity.owner_id == current_user["id"])

    total_opportunities = opp_query.count()
    won_opportunities = opp_query.filter(Opportunity.status == 1).count()

    contract_query = db.query(Contract)
    if current_user["role"] == "sales":
        contract_query = contract_query.filter(Contract.owner_id == current_user["id"])

    total_contracts = contract_query.count()
    total_contract_amount = contract_query.with_entities(func.sum(Contract.total_amount)).scalar() or 0

    return {
        "code": 200,
        "message": "success",
        "data": {
            "customers": {
                "total": total_customers,
                "new_this_month": new_customers_this_month
            },
            "leads": {
                "total": total_leads,
                "converted": converted_leads,
                "conversion_rate": round(converted_leads / total_leads * 100, 2) if total_leads > 0 else 0
            },
            "opportunities": {
                "total": total_opportunities,
                "won": won_opportunities,
                "win_rate": round(won_opportunities / total_opportunities * 100, 2) if total_opportunities > 0 else 0
            },
            "contracts": {
                "total": total_contracts,
                "total_amount": float(total_contract_amount)
            }
        }
    }


@router.get("/payment-analysis", response_model=dict)
def get_payment_analysis(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    status: Optional[int] = Query(None, description="付款状态 0-待付 1-已付 2-逾期"),
    owner_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """回款分析 - 支持状态和负责人筛选"""
    from app.models import ContractPaymentPlan, Contract

    query = db.query(ContractPaymentPlan).join(
        Contract, ContractPaymentPlan.contract_id == Contract.id
    )

    if current_user["role"] == "sales":
        query = query.filter(Contract.owner_id == current_user["id"])

    if start_date:
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        query = query.filter(ContractPaymentPlan.plan_date >= start_dt)
    if end_date:
        end_dt = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)
        query = query.filter(ContractPaymentPlan.plan_date < end_dt)
    if status is not None:
        query = query.filter(ContractPaymentPlan.status == status)
    if owner_id:
        query = query.filter(Contract.owner_id == owner_id)

    total = query.count()
    paid = query.filter(ContractPaymentPlan.status == 1).count()
    unpaid = query.filter(ContractPaymentPlan.status == 0).count()
    overdue = query.filter(ContractPaymentPlan.status == 2).count()

    total_amount = query.with_entities(func.sum(ContractPaymentPlan.plan_amount)).scalar() or 0
    paid_amount = query.filter(ContractPaymentPlan.status == 1).with_entities(
        func.sum(ContractPaymentPlan.plan_amount)
    ).scalar() or 0

    return {
        "code": 200,
        "message": "success",
        "data": {
            "summary": {
                "total_count": total,
                "paid_count": paid,
                "unpaid_count": unpaid,
                "overdue_count": overdue
            },
            "amount": {
                "total_amount": float(total_amount),
                "paid_amount": float(paid_amount),
                "unpaid_amount": float(total_amount) - float(paid_amount),
                "overdue_amount": float(query.filter(ContractPaymentPlan.status == 2).with_entities(
                    func.sum(ContractPaymentPlan.plan_amount)
                ).scalar() or 0)
            },
            "payment_rate": round(float(paid_amount) / float(total_amount) * 100, 1) if total_amount else 0
        }
    }


@router.get("/customer-segmentation", response_model=dict)
def get_customer_segmentation(
    level: Optional[str] = Query(None, description="客户等级"),
    industry: Optional[str] = Query(None, description="行业"),
    region: Optional[str] = Query(None, description="地区"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """客户分层分析 - 支持多维度筛选"""
    from app.models import Customer, Contract

    query = db.query(Customer)

    if current_user["role"] == "sales":
        query = query.filter(Customer.owner_id == current_user["id"])

    if level:
        query = query.filter(Customer.level == level)
    if industry:
        query = query.filter(Customer.industry == industry)
    if region:
        query = query.filter(Customer.province == region)

    total_customers = query.count()
    a_level = query.filter(Customer.level == "A").count()
    b_level = query.filter(Customer.level == "B").count()
    c_level = query.filter(Customer.level == "C").count()

    customers_with_contracts = query.join(Contract, Customer.id == Contract.customer_id).distinct().count()

    total_revenue = db.query(func.sum(Contract.total_amount)).join(
        Customer, Contract.customer_id == Customer.id
    )

    if current_user["role"] == "sales":
        total_revenue = total_revenue.filter(Customer.owner_id == current_user["id"])
    if level:
        total_revenue = total_revenue.filter(Customer.level == level)
    if industry:
        total_revenue = total_revenue.filter(Customer.industry == industry)
    if region:
        total_revenue = total_revenue.filter(Customer.province == region)

    total_revenue = total_revenue.scalar() or 0

    return {
        "code": 200,
        "message": "success",
        "data": {
            "total_customers": total_customers,
            "level_distribution": {
                "A": a_level,
                "B": b_level,
                "C": c_level,
                "ungraded": total_customers - a_level - b_level - c_level
            },
            "customers_with_contracts": customers_with_contracts,
            "total_revenue": float(total_revenue),
            "avg_revenue_per_customer": round(float(total_revenue) / customers_with_contracts, 2) if customers_with_contracts else 0
        }
    }


@router.get("/opportunity-pipeline", response_model=dict)
def get_opportunity_pipeline(
    stage: Optional[str] = Query(None, description="商机阶段"),
    source: Optional[str] = Query(None, description="商机来源"),
    owner_id: Optional[int] = Query(None),
    probability_min: Optional[float] = Query(None, description="最小概率"),
    probability_max: Optional[float] = Query(None, description="最大概率"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """商机管道分析 - 支持阶段和概率筛选"""
    from app.models import Opportunity

    query = db.query(Opportunity)

    if current_user["role"] == "sales":
        query = query.filter(Opportunity.owner_id == current_user["id"])

    if stage:
        query = query.filter(Opportunity.stage == stage)
    if source:
        query = query.filter(Opportunity.source == source)
    if owner_id:
        query = query.filter(Opportunity.owner_id == owner_id)
    if probability_min is not None:
        query = query.filter(Opportunity.probability >= probability_min)
    if probability_max is not None:
        query = query.filter(Opportunity.probability <= probability_max)

    stages = ["初步接触", "需求确认", "方案报价", "商务谈判", "合同审核"]
    pipeline = []

    for s in stages:
        stage_query = query.filter(Opportunity.stage == s)
        pipeline.append({
            "stage": s,
            "count": stage_query.count(),
            "total_amount": float(stage_query.with_entities(func.sum(Opportunity.amount)).scalar() or 0),
            "avg_probability": round(float(stage_query.with_entities(func.avg(Opportunity.probability)).scalar() or 0), 1)
        })

    return {
        "code": 200,
        "message": "success",
        "data": {
            "pipeline": pipeline,
            "summary": {
                "total_count": query.count(),
                "total_amount": float(query.with_entities(func.sum(Opportunity.amount)).scalar() or 0),
                "weighted_amount": float(query.with_entities(func.sum(Opportunity.probability * Opportunity.amount / 100)).scalar() or 0)
            }
        }
    }


@router.get("/activity-summary", response_model=dict)
def get_activity_summary(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    activity_type: Optional[str] = Query(None, description="活动类型"),
    owner_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """跟进活动汇总 - 支持类型筛选"""
    from app.models import FollowUp

    query = db.query(FollowUp)

    if current_user["role"] == "sales":
        query = query.filter(FollowUp.follow_person == current_user["id"])

    if start_date:
        query = query.filter(FollowUp.follow_time >= datetime.strptime(start_date, "%Y-%m-%d"))
    if end_date:
        query = query.filter(FollowUp.follow_time <= datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1))
    if activity_type:
        query = query.filter(FollowUp.follow_type == activity_type)
    if owner_id:
        query = query.filter(FollowUp.follow_person == owner_id)

    total = query.count()

    type_summary = db.query(
        FollowUp.follow_type,
        func.count(FollowUp.id).label('count')
    ).filter(
        FollowUp.id.in_([f.id for f in query.all()])
    ).group_by(FollowUp.follow_type).all() if total > 0 else []

    return {
        "code": 200,
        "message": "success",
        "data": {
            "total_activities": total,
            "by_type": [{"type": t[0] or "未分类", "count": t[1]} for t in type_summary]
        }
    }
