from datetime import date, datetime
from typing import Optional, List, Any
from pydantic import BaseModel, Field, model_validator, ConfigDict


class CleanModel(BaseModel):
    model_config = ConfigDict(extra='ignore')

    @model_validator(mode='before')
    @classmethod
    def clean_empty_strings(cls, data: Any) -> Any:
        if isinstance(data, dict):
            cleaned = {}
            int_fields = set()
            float_fields = set()
            for field_name, field_info in cls.model_fields.items():
                annotation = field_info.annotation
                if annotation is int:
                    int_fields.add(field_name)
                elif annotation is Optional[int]:
                    int_fields.add(field_name)
                elif annotation is float:
                    float_fields.add(field_name)
                elif annotation is Optional[float]:
                    float_fields.add(field_name)
            for key, value in data.items():
                if value == '' or value == 'null' or value == 'undefined':
                    cleaned[key] = None
                elif isinstance(value, str) and value.strip() == '':
                    cleaned[key] = None
                elif key in int_fields and isinstance(value, str):
                    try:
                        cleaned[key] = int(value)
                    except (ValueError, TypeError):
                        cleaned[key] = None
                elif key in float_fields and isinstance(value, str):
                    try:
                        cleaned[key] = float(value)
                    except (ValueError, TypeError):
                        cleaned[key] = None
                else:
                    cleaned[key] = value
            return cleaned
        return data


# ========== 客户相关Schemas ==========

class CustomerBase(CleanModel):
    company_name: str
    entid: Optional[str] = None
    business_status: Optional[str] = None
    legal_person: Optional[str] = None
    registered_capital: Optional[str] = None
    paid_capital: Optional[str] = None
    establish_date: Optional[date] = None
    approval_date: Optional[date] = None
    business_period: Optional[str] = None
    province: Optional[str] = None
    city: Optional[str] = None
    district: Optional[str] = None
    phone: Optional[str] = None
    additional_phones: Optional[str] = None
    email: Optional[str] = None
    additional_emails: Optional[str] = None
    credit_code: Optional[str] = None
    tax_id: Optional[str] = None
    business_reg_no: Optional[str] = None
    org_code: Optional[str] = None
    insured_count: Optional[str] = None
    company_type: Optional[str] = None
    industry: Optional[str] = None
    former_name: Optional[str] = None
    address: Optional[str] = None
    annual_report_address: Optional[str] = None
    website: Optional[str] = None
    business_scope: Optional[str] = None
    store_name: Optional[str] = None
    is_chain: Optional[int] = 0
    contact_person: Optional[str] = None
    level: Optional[str] = None
    source: Optional[str] = "手动录入"
    tags: Optional[str] = None
    remark: Optional[str] = None
    introducer: Optional[str] = None
    introducer_relation: Optional[str] = ""


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(CleanModel):
    business_status: Optional[str] = None
    legal_person: Optional[str] = None
    registered_capital: Optional[str] = None
    paid_capital: Optional[str] = None
    establish_date: Optional[date] = None
    approval_date: Optional[date] = None
    business_period: Optional[str] = None
    province: Optional[str] = None
    city: Optional[str] = None
    district: Optional[str] = None
    phone: Optional[str] = None
    additional_phones: Optional[str] = None
    email: Optional[str] = None
    additional_emails: Optional[str] = None
    credit_code: Optional[str] = None
    tax_id: Optional[str] = None
    business_reg_no: Optional[str] = None
    org_code: Optional[str] = None
    insured_count: Optional[str] = None
    company_type: Optional[str] = None
    industry: Optional[str] = None
    former_name: Optional[str] = None
    address: Optional[str] = None
    annual_report_address: Optional[str] = None
    website: Optional[str] = None
    business_scope: Optional[str] = None
    store_name: Optional[str] = None
    is_chain: Optional[int] = None
    contact_person: Optional[str] = None
    level: Optional[str] = None
    source: Optional[str] = None
    tags: Optional[str] = None
    owner_id: Optional[int] = None
    status: Optional[int] = None
    last_follow_time: Optional[datetime] = None
    last_deal_time: Optional[datetime] = None
    remark: Optional[str] = None
    introducer: Optional[str] = None
    introducer_relation: Optional[str] = None


class CustomerResponse(CleanModel):
    id: int
    owner_id: Optional[int] = None
    status: Optional[int] = None
    last_follow_time: Optional[datetime] = None
    last_deal_time: Optional[datetime] = None
    create_time: Optional[datetime] = None
    update_time: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True, extra='ignore')


# ========== 通用响应 ==========

class PageResponse(BaseModel):
    total: int
    page: int
    size: int
    items: list


class Response(BaseModel):
    code: int = 200
    message: str = "success"
    data: Optional[dict] = None


class LoginRequest(CleanModel):
    username: str
    password: str


class LoginResponse(CleanModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


class RegisterRequest(CleanModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6, max_length=100)
    real_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None


# ========== 线索相关Schemas ==========

class LeadBase(CleanModel):
    company_name: str
    entid: Optional[str] = None
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    position: Optional[str] = None
    source: Optional[str] = None
    industry: Optional[str] = None
    province: Optional[str] = None
    city: Optional[str] = None
    address: Optional[str] = None
    level: Optional[str] = None
    remark: Optional[str] = None


class LeadCreate(LeadBase):
    pass


class LeadUpdate(CleanModel):
    entid: Optional[str] = None
    contact_person: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    position: Optional[str] = None
    source: Optional[str] = None
    industry: Optional[str] = None
    province: Optional[str] = None
    city: Optional[str] = None
    address: Optional[str] = None
    level: Optional[str] = None
    status: Optional[int] = None
    remark: Optional[str] = None
    owner_id: Optional[int] = None


# ========== 商机相关Schemas ==========

class OpportunityBase(CleanModel):
    name: str
    customer_id: int
    amount: Optional[float] = None
    stage: Optional[str] = None
    probability: Optional[int] = None
    expected_close_date: Optional[date] = None
    product_info: Optional[str] = None
    remark: Optional[str] = None


class OpportunityCreate(OpportunityBase):
    pass


class OpportunityUpdate(CleanModel):
    name: Optional[str] = None
    customer_id: Optional[int] = None
    amount: Optional[float] = None
    stage: Optional[str] = None
    probability: Optional[int] = None
    expected_close_date: Optional[date] = None
    product_info: Optional[str] = None
    remark: Optional[str] = None
    status: Optional[int] = None
    close_date: Optional[date] = None
    quotation_id: Optional[int] = None


# ========== 合同相关Schemas ==========

class ContractBase(CleanModel):
    contract_no: Optional[str] = None
    contract_name: str
    customer_id: int
    opportunity_id: Optional[int] = None
    quotation_id: Optional[int] = None
    contract_type: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    total_amount: Optional[float] = None
    remark: Optional[str] = None


class ContractCreate(ContractBase):
    pass


class ContractUpdate(CleanModel):
    contract_name: Optional[str] = None
    customer_id: Optional[int] = None
    opportunity_id: Optional[int] = None
    quotation_id: Optional[int] = None
    contract_type: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    total_amount: Optional[float] = None
    paid_amount: Optional[float] = None
    status: Optional[int] = None
    remark: Optional[str] = None
    file_path: Optional[str] = None
    sign_date: Optional[date] = None


class ContractPaymentCreate(CleanModel):
    contract_id: int
    customer_id: Optional[int] = None
    amount: float
    payment_date: Optional[date] = None
    payment_method: Optional[str] = None
    payment_no: Optional[str] = None
    remark: Optional[str] = None


class ContractPaymentUpdate(CleanModel):
    amount: Optional[float] = None
    payment_date: Optional[date] = None
    payment_method: Optional[str] = None
    payment_no: Optional[str] = None
    remark: Optional[str] = None


# ========== 交付/回访/续费Schemas ==========

class DeliveryBase(CleanModel):
    delivery_no: Optional[str] = None
    contract_id: Optional[int] = None
    customer_id: Optional[int] = None
    delivery_type: Optional[str] = None
    delivery_date: Optional[date] = None
    remark: Optional[str] = None


class DeliveryCreate(DeliveryBase):
    pass


class DeliveryUpdate(CleanModel):
    delivery_type: Optional[str] = None
    delivery_date: Optional[date] = None
    status: Optional[int] = None
    remark: Optional[str] = None
    accept_date: Optional[date] = None
    accept_status: Optional[int] = None


class DeliveryItemCreate(CleanModel):
    delivery_id: int
    product_id: Optional[int] = None
    product_name: Optional[str] = None
    quantity: Optional[int] = 1
    delivered_quantity: Optional[int] = 0
    remark: Optional[str] = None


class DeliveryItemUpdate(CleanModel):
    product_id: Optional[int] = None
    product_name: Optional[str] = None
    quantity: Optional[int] = None
    delivered_quantity: Optional[int] = None
    remark: Optional[str] = None


class FollowUpBase(CleanModel):
    customer_id: int
    contract_id: Optional[int] = None
    follow_type: Optional[str] = None
    follow_time: Optional[str] = None
    content: Optional[str] = None
    feedback: Optional[str] = None
    next_follow_time: Optional[str] = None
    satisfaction: Optional[int] = None
    problem: Optional[str] = None
    resolution: Optional[str] = None


class FollowUpCreate(FollowUpBase):
    pass


class FollowUpUpdate(CleanModel):
    follow_type: Optional[str] = None
    follow_time: Optional[str] = None
    content: Optional[str] = None
    feedback: Optional[str] = None
    next_follow_time: Optional[str] = None
    satisfaction: Optional[int] = None
    problem: Optional[str] = None
    resolution: Optional[str] = None
    status: Optional[int] = None


class RenewalBase(CleanModel):
    contract_id: int
    customer_id: Optional[int] = None
    renewal_contract_no: Optional[str] = None
    renewal_amount: Optional[float] = None
    renewal_start_date: Optional[date] = None
    renewal_end_date: Optional[date] = None
    reminder_date: Optional[date] = None
    remark: Optional[str] = None


class RenewalCreate(RenewalBase):
    pass


class RenewalUpdate(CleanModel):
    renewal_contract_no: Optional[str] = None
    renewal_amount: Optional[float] = None
    renewal_start_date: Optional[date] = None
    renewal_end_date: Optional[date] = None
    status: Optional[int] = None
    reminder_date: Optional[date] = None
    reminder_status: Optional[int] = None
    remark: Optional[str] = None


# ========== 报价相关Schemas ==========

class QuotationItemCreate(CleanModel):
    quotation_id: Optional[int] = None
    product_id: Optional[int] = None
    product_name: Optional[str] = None
    quantity: Optional[int] = 1
    unit_price: Optional[float] = 0
    subtotal: Optional[float] = 0
    remark: Optional[str] = None


class QuotationItemUpdate(CleanModel):
    product_id: Optional[int] = None
    product_name: Optional[str] = None
    quantity: Optional[int] = None
    unit_price: Optional[float] = None
    subtotal: Optional[float] = None
    remark: Optional[str] = None


class QuotationBase(CleanModel):
    customer_id: int
    opportunity_id: Optional[int] = None
    total_amount: Optional[float] = 0
    discount: Optional[float] = 1.0
    discount_amount: Optional[float] = 0
    deal_amount: Optional[float] = None
    final_amount: Optional[float] = 0
    valid_until: Optional[date] = None
    remark: Optional[str] = None


class QuotationCreate(QuotationBase):
    items: Optional[list[QuotationItemCreate]] = []


class QuotationUpdate(CleanModel):
    customer_id: Optional[int] = None
    opportunity_id: Optional[int] = None
    total_amount: Optional[float] = None
    discount: Optional[float] = None
    discount_amount: Optional[float] = None
    deal_amount: Optional[float] = None
    final_amount: Optional[float] = None
    valid_until: Optional[date] = None
    status: Optional[int] = None
    remark: Optional[str] = None
    contract_id: Optional[int] = None


# ========== 成本利润Schemas ==========

class CostProfitCreate(CleanModel):
    contract_id: Optional[int] = None
    customer_id: Optional[int] = None
    project_name: Optional[str] = None
    revenue: Optional[float] = None
    product_cost: Optional[float] = None
    labor_cost: Optional[float] = None
    other_cost: Optional[float] = None
    total_cost: Optional[float] = None
    profit: Optional[float] = None
    profit_rate: Optional[float] = None
    remark: Optional[str] = None


class CostProfitUpdate(CleanModel):
    contract_id: Optional[int] = None
    customer_id: Optional[int] = None
    project_name: Optional[str] = None
    revenue: Optional[float] = None
    product_cost: Optional[float] = None
    labor_cost: Optional[float] = None
    other_cost: Optional[float] = None
    total_cost: Optional[float] = None
    profit: Optional[float] = None
    profit_rate: Optional[float] = None
    remark: Optional[str] = None


class PerformanceCreate(CleanModel):
    owner_id: int
    year: int
    month: int
    target_amount: Optional[float] = None


class PerformanceUpdate(CleanModel):
    target_amount: Optional[float] = None
    contract_amount: Optional[float] = None
    paid_amount: Optional[float] = None
    contract_count: Optional[int] = None
    customer_count: Optional[int] = None
    commission: Optional[float] = None


# ========== 产品相关Schemas ==========

class ProductCreate(CleanModel):
    product_code: Optional[str] = None
    name: str = Field(..., min_length=1, max_length=200)
    category: Optional[str] = None
    specification: Optional[str] = None
    unit: Optional[str] = "套"
    cost_price: Optional[float] = None
    sale_price: Optional[float] = None
    min_price: Optional[float] = None
    stock_quantity: Optional[int] = 0
    status: Optional[int] = 1
    description: Optional[str] = None


class ProductUpdate(CleanModel):
    product_code: Optional[str] = None
    name: Optional[str] = None
    category: Optional[str] = None
    specification: Optional[str] = None
    unit: Optional[str] = None
    cost_price: Optional[float] = None
    sale_price: Optional[float] = None
    min_price: Optional[float] = None
    stock_quantity: Optional[int] = None
    status: Optional[int] = None
    description: Optional[str] = None


# ========== 跟进记录Schemas ==========

class FollowRecordCreate(CleanModel):
    customer_id: int
    contract_id: Optional[int] = None
    follow_type: Optional[str] = None
    follow_time: Optional[str] = None
    content: Optional[str] = None
    feedback: Optional[str] = None
    next_follow_time: Optional[str] = None
    satisfaction: Optional[int] = None
    problem: Optional[str] = None
    resolution: Optional[str] = None
    status: Optional[int] = 0


class FollowRecordUpdate(CleanModel):
    follow_type: Optional[str] = None
    follow_time: Optional[str] = None
    content: Optional[str] = None
    feedback: Optional[str] = None
    next_follow_time: Optional[str] = None
    satisfaction: Optional[int] = None
    problem: Optional[str] = None
    resolution: Optional[str] = None
    status: Optional[int] = None


# ========== 审批相关Schemas ==========

class ApprovalRequestCreate(CleanModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: Optional[str] = None
    request_type: str = Field(..., pattern="^(quotation|contract|discount|refund)$")
    related_id: Optional[int] = None
    related_type: Optional[str] = None
    approver_ids: list[int] = Field(..., min_length=1)


class ApprovalAction(CleanModel):
    action: str = Field(..., pattern="^(approve|reject)$")
    remark: Optional[str] = None


# ========== 提醒相关Schemas ==========

class ReminderCreate(CleanModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: Optional[str] = None
    reminder_time: datetime
    reminder_type: Optional[str] = None
    related_id: Optional[int] = None
    related_type: Optional[str] = None
    is_recurring: Optional[bool] = False
    recurring_rule: Optional[str] = None


class ReminderUpdate(CleanModel):
    title: Optional[str] = None
    content: Optional[str] = None
    reminder_time: Optional[datetime] = None
    reminder_type: Optional[str] = None
    status: Optional[int] = None
    is_recurring: Optional[bool] = None
    recurring_rule: Optional[str] = None
