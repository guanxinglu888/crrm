from datetime import datetime
from sqlalchemy import Column, BigInteger, String, Integer, DateTime, Text, Date, DECIMAL, Float, Boolean, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.base import BaseMixin


class Customer(BaseMixin, Base):
    __tablename__ = "customer"

    company_name = Column(String(300), index=True, nullable=False, comment="企业名称")
    entid = Column(String(100), comment="RiskBird企业ID")
    business_status = Column(String(50), default="开业", comment="经营状态")
    legal_person = Column(String(100), comment="法定代表人")
    registered_capital = Column(String(100), comment="注册资本")
    paid_capital = Column(String(100), comment="实缴资本")
    establish_date = Column(Date, comment="成立日期")
    approval_date = Column(Date, comment="核准日期")
    business_period = Column(String(200), comment="营业期限")
    province = Column(String(50), index=True, comment="所属省份")
    city = Column(String(50), comment="所属城市")
    district = Column(String(50), comment="所属区县")
    phone = Column(String(200), comment="电话")
    additional_phones = Column(String(500), comment="更多电话")
    email = Column(String(200), comment="邮箱")
    additional_emails = Column(String(500), comment="更多邮箱")
    credit_code = Column(String(50), unique=True, index=True, comment="统一社会信用代码")
    tax_id = Column(String(50), comment="纳税人识别号")
    business_reg_no = Column(String(50), comment="工商注册号")
    org_code = Column(String(50), comment="组织机构代码")
    insured_count = Column(String(50), comment="参保人数")
    company_type = Column(String(100), comment="企业类型")
    industry = Column(String(100), index=True, comment="所属行业")
    former_name = Column(String(200), comment="曾用名")
    address = Column(String(500), comment="注册地址")
    annual_report_address = Column(String(500), comment="最新年报地址")
    website = Column(String(200), comment="网址")
    business_scope = Column(Text, comment="经营范围")
    store_name = Column(String(200), comment="门店名称")
    is_chain = Column(Integer, default=0, comment="是否连锁 0-否 1-是")
    contact_person = Column(String(100), comment="联系人")
    level = Column(String(10), index=True, comment="客户等级 A/B/C/D")
    source = Column(String(100), default="手动录入", comment="来源渠道")
    tags = Column(String(500), comment="标签")
    owner_id = Column(BigInteger, ForeignKey("user.id"), index=True, comment="所属销售")
    status = Column(Integer, default=1, index=True, comment="状态 0-公海 1-私有 2-已成交 3-已流失")
    last_follow_time = Column(DateTime, comment="最后跟进时间")
    last_deal_time = Column(DateTime, comment="最后成交时间")
    remark = Column(Text, comment="备注")
    create_by = Column(BigInteger, ForeignKey("user.id"), comment="创建人")

    owner = relationship("User", foreign_keys=[owner_id], backref="customers")
    creator = relationship("User", foreign_keys=[create_by])

    budget_range = Column(String(100), comment="预算范围")
    customer_score = Column(Integer, default=0, comment="客户评分 0-100")
    is_decision_maker = Column(Boolean, default=False, comment="联系人是否为决策者")
    decision_role = Column(String(100), comment="决策角色")
    contact_wechat = Column(String(50), comment="微信号")
    contact_qq = Column(String(20), comment="QQ号")
    employee_count = Column(Integer, comment="企业员工人数")
    annual_revenue = Column(DECIMAL(14, 2), comment="企业年营收（万元）")
    converted_from_lead_id = Column(BigInteger, comment="转化来源线索ID")
    introducer = Column(String(100), index=True, comment="介绍人姓名")
    introducer_relation = Column(String(50), default="", comment="与介绍人关系")

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class User(BaseMixin, Base):
    __tablename__ = "user"

    username = Column(String(50), unique=True, index=True, nullable=False, comment="用户名")
    password = Column(String(200), nullable=False, comment="密码")
    real_name = Column(String(100), comment="真实姓名")
    phone = Column(String(20), comment="手机号")
    email = Column(String(100), comment="邮箱")
    role = Column(String(50), default="sales", comment="角色 admin/sales_manager/sales/customer_service")
    status = Column(Integer, default=1, comment="状态 0-禁用 1-启用")
    avatar = Column(String(200), comment="头像")
    department = Column(String(100), comment="部门")
    position = Column(String(100), comment="职位")

    def to_dict(self):
        result = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if 'password' in result:
            del result['password']
        return result


class SeaCustomer(BaseMixin, Base):
    __tablename__ = "sea_customer"

    company_name = Column(String(300), index=True, nullable=False, comment="企业名称")
    entid = Column(String(100), comment="RiskBird企业ID")
    business_status = Column(String(50), default="开业", comment="经营状态")
    legal_person = Column(String(100), comment="法定代表人")
    registered_capital = Column(String(100), comment="注册资本")
    paid_capital = Column(String(100), comment="实缴资本")
    establish_date = Column(Date, comment="成立日期")
    approval_date = Column(Date, comment="核准日期")
    business_period = Column(String(200), comment="营业期限")
    province = Column(String(50), comment="所属省份")
    city = Column(String(50), comment="所属城市")
    district = Column(String(50), comment="所属区县")
    phone = Column(String(200), comment="电话")
    additional_phones = Column(String(500), comment="更多电话")
    email = Column(String(200), comment="邮箱")
    additional_emails = Column(String(500), comment="更多邮箱")
    credit_code = Column(String(50), unique=True, index=True, comment="统一社会信用代码")
    tax_id = Column(String(50), comment="纳税人识别号")
    business_reg_no = Column(String(50), comment="工商注册号")
    org_code = Column(String(50), comment="组织机构代码")
    insured_count = Column(String(50), comment="参保人数")
    company_type = Column(String(100), comment="企业类型")
    industry = Column(String(100), index=True, comment="所属行业")
    former_name = Column(String(200), comment="曾用名")
    address = Column(String(500), comment="注册地址")
    annual_report_address = Column(String(500), comment="最新年报地址")
    website = Column(String(200), comment="网址")
    business_scope = Column(Text, comment="经营范围")
    store_name = Column(String(200), comment="门店名称")
    is_chain = Column(Integer, default=0, comment="是否连锁 0-否 1-是")
    contact_person = Column(String(100), comment="联系人")
    level = Column(String(10), comment="客户等级 A/B/C/D")
    source = Column(String(100), comment="来源渠道")
    tags = Column(String(500), comment="标签")
    enter_reason = Column(String(200), comment="进入公海原因")
    claim_count = Column(Integer, default=0, comment="被领取次数")
    last_owner_id = Column(BigInteger, ForeignKey("user.id"), comment="最后所属销售")

    last_owner = relationship("User", foreign_keys=[last_owner_id])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class Lead(BaseMixin, Base):
    __tablename__ = "lead"
    __table_args__ = (
        Index('ix_lead_owner_status', 'owner_id', 'status'),
    )

    company_name = Column(String(300), index=True, nullable=False, comment="企业名称")
    entid = Column(String(100), comment="RiskBird企业ID")
    contact_person = Column(String(100), comment="联系人")
    phone = Column(String(50), comment="联系电话")
    email = Column(String(100), comment="邮箱")
    position = Column(String(100), comment="职位")
    source = Column(String(100), index=True, comment="来源渠道")
    industry = Column(String(100), comment="行业")
    province = Column(String(50), comment="省份")
    city = Column(String(50), comment="城市")
    address = Column(String(500), comment="地址")
    level = Column(String(10), index=True, comment="线索等级 A/B/C/D")
    status = Column(Integer, default=0, index=True, comment="状态 0-新建 1-已联系 2-已转化 3-无效")
    owner_id = Column(BigInteger, ForeignKey("user.id"), index=True, comment="负责人")
    remark = Column(Text, comment="备注")
    convert_time = Column(DateTime, comment="转化时间")
    customer_id = Column(BigInteger, ForeignKey("customer.id"), comment="转化后的客户ID")

    owner = relationship("User", foreign_keys=[owner_id])
    converted_customer = relationship("Customer", foreign_keys=[customer_id])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class Opportunity(BaseMixin, Base):
    __tablename__ = "opportunity"
    __table_args__ = (
        Index('ix_opportunity_customer_status', 'customer_id', 'status'),
        Index('ix_opportunity_owner_stage', 'owner_id', 'stage'),
    )

    name = Column(String(200), nullable=False, comment="商机名称")
    customer_id = Column(BigInteger, ForeignKey("customer.id"), nullable=False, comment="客户ID")
    amount = Column(DECIMAL(15, 2), comment="预计金额")
    stage = Column(String(50), index=True, comment="阶段 需求确认/方案报价/谈判审核/赢单/输单")
    probability = Column(Integer, comment="成功率")
    expected_close_date = Column(Date, comment="预计成交日期")
    owner_id = Column(BigInteger, ForeignKey("user.id"), index=True, comment="负责人")
    product_info = Column(Text, comment="产品信息")
    remark = Column(Text, comment="备注")
    status = Column(Integer, default=0, index=True, comment="状态 0-进行中 1-已成交 2-已关闭")
    close_date = Column(Date, comment="实际成交日期")
    close_reason = Column(String(50), comment="关闭原因 输单/客户放弃/预算取消/其他")
    close_note = Column(Text, comment="关闭说明")
    quotation_id = Column(BigInteger, ForeignKey("quotation.id"), comment="关联报价ID")

    customer = relationship("Customer", foreign_keys=[customer_id])
    owner = relationship("User", foreign_keys=[owner_id])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class Product(BaseMixin, Base):
    __tablename__ = "product"

    product_code = Column(String(50), unique=True, comment="产品编码")
    name = Column(String(200), nullable=False, comment="产品名称")
    category = Column(String(100), comment="产品分类 软件/硬件")
    specification = Column(String(200), comment="规格型号")
    unit = Column(String(20), default="套", comment="单位")
    cost_price = Column(DECIMAL(15, 2), comment="成本价")
    sale_price = Column(DECIMAL(15, 2), comment="销售价")
    min_price = Column(DECIMAL(15, 2), comment="最低价格")
    stock_quantity = Column(Integer, default=0, comment="库存数量")
    status = Column(Integer, default=1, comment="状态 0-停用 1-启用")
    description = Column(Text, comment="产品描述")

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class ProductCategory(Base):
    __tablename__ = "product_category"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment="分类名称")
    code = Column(String(50), unique=True, comment="分类编码")
    parent_id = Column(BigInteger, ForeignKey("product_category.id"), nullable=True, comment="上级分类ID")
    sort_order = Column(Integer, default=0, comment="排序")
    description = Column(Text, comment="描述")
    status = Column(Integer, default=1, comment="状态 0-禁用 1-启用")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")

    def to_dict(self):
        result = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if hasattr(self, 'children') and self.children:
            result['children'] = [c.to_dict() for c in self.children]
        return result


ProductCategory.parent = relationship(
    "ProductCategory", 
    remote_side=lambda: [ProductCategory.id], 
    backref="children"
)


class Quotation(BaseMixin, Base):
    """报价单主表 - 对齐实际数据库结构"""
    __tablename__ = "quotation"
    __table_args__ = (
        Index('ix_quotation_customer_status', 'customer_id', 'status'),
    )

    quotation_no = Column(String(50), comment="报价单编号")
    customer_id = Column(BigInteger, ForeignKey("customer.id"), comment="关联客户ID")
    opportunity_id = Column(BigInteger, ForeignKey("opportunity.id"), comment="关联商机ID")
    total_amount = Column(DECIMAL(15, 2), comment="总金额")
    discount = Column(Float, comment="折扣")
    final_amount = Column(DECIMAL(15, 2), comment="最终金额")
    valid_until = Column(Date, comment="有效期至")
    status = Column(Integer, comment="状态")
    remark = Column(Text, comment="备注")
    owner_id = Column(BigInteger, comment="负责人ID")
    contract_id = Column(BigInteger, comment="关联合同ID")
    quotation_title = Column(String(200), comment="报价单标题")
    contact_person = Column(String(100), comment="联系人")
    subtotal = Column(DECIMAL(12, 2), default=0.00, comment="小计金额")
    discount_amount = Column(DECIMAL(12, 2), default=0.00, comment="折扣金额")
    validity_days = Column(Integer, default=30, comment="有效天数")
    deal_amount = Column(DECIMAL(15, 2), comment="成交金额")

    customer = relationship("Customer", foreign_keys=[customer_id])
    items = relationship("QuotationItem", backref="quotation")

    def to_dict(self):
        result = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        # 添加兼容字段
        result['customer_name'] = ''
        result['creator_name'] = ''
        result['creator_id'] = self.owner_id
        result['deleted'] = 0
        return result


class QuotationItem(BaseMixin, Base):
    """报价单明细表 - 对齐实际数据库结构"""
    __tablename__ = "quotation_item"
    __table_args__ = (
        Index('ix_quotation_item_quotation', 'quotation_id'),
    )

    quotation_id = Column(BigInteger, ForeignKey("quotation.id"), comment="关联报价单ID")
    product_id = Column(BigInteger, ForeignKey("product.id"), comment="产品ID")
    product_name = Column(String(200), comment="产品名称")
    quantity = Column(Integer, comment="数量")
    unit_price = Column(DECIMAL(15, 2), comment="单价")
    subtotal = Column(DECIMAL(15, 2), comment="小计")
    remark = Column(String(500), comment="备注")
    specification = Column(String(200), comment="规格")
    unit = Column(String(50), comment="单位")
    category = Column(String(100), comment="类别")

    product = relationship("Product", foreign_keys=[product_id])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class Contract(BaseMixin, Base):
    __tablename__ = "contract"
    __table_args__ = (
        Index('ix_contract_customer_status', 'customer_id', 'status'),
        Index('ix_contract_owner_type', 'owner_id', 'contract_type'),
    )

    contract_no = Column(String(50), unique=True, comment="合同编号")
    contract_name = Column(String(200), nullable=False, comment="合同名称")
    customer_id = Column(BigInteger, ForeignKey("customer.id"), nullable=False, comment="客户ID")
    opportunity_id = Column(BigInteger, ForeignKey("opportunity.id"), comment="商机ID")
    quotation_id = Column(BigInteger, ForeignKey("quotation.id"), comment="报价ID")
    contract_type = Column(String(50), comment="合同类型 销售/采购/服务")
    start_date = Column(Date, comment="开始日期")
    end_date = Column(Date, comment="结束日期")
    total_amount = Column(DECIMAL(15, 2), comment="合同金额")
    paid_amount = Column(DECIMAL(15, 2), default=0, comment="已付金额")
    status = Column(Integer, default=0, index=True, comment="状态 0-草稿 1-执行中 2-已完成 3-已终止")
    remark = Column(Text, comment="备注")
    owner_id = Column(BigInteger, ForeignKey("user.id"), index=True, comment="负责人")
    file_path = Column(String(500), comment="合同文件路径")
    sign_date = Column(Date, comment="签订日期")
    payment_method = Column(String(50), default="银行转账", comment="付款方式 一次性/分期/预付/月结")
    contact_person = Column(String(100), comment="联系人")

    customer = relationship("Customer", foreign_keys=[customer_id])
    owner = relationship("User", foreign_keys=[owner_id])
    payments = relationship("ContractPayment", backref="contract", cascade="all, delete-orphan")

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class Delivery(BaseMixin, Base):
    __tablename__ = "delivery"
    __table_args__ = (
        Index('ix_delivery_contract_status', 'contract_id', 'status'),
    )

    delivery_no = Column(String(50), unique=True, comment="交付单号")
    contract_id = Column(BigInteger, ForeignKey("contract.id"), nullable=False, comment="合同ID")
    customer_id = Column(BigInteger, ForeignKey("customer.id"), comment="客户ID")
    delivery_type = Column(String(50), comment="交付类型 软件交付/硬件发货/服务交付")
    delivery_date = Column(Date, comment="交付日期")
    status = Column(Integer, default=0, index=True, comment="状态 0-待交付 1-交付中 2-已交付 3-已验收")
    remark = Column(Text, comment="备注")
    owner_id = Column(BigInteger, ForeignKey("user.id"), index=True, comment="负责人")
    accept_date = Column(Date, comment="验收日期")
    accept_status = Column(Integer, default=0, comment="验收状态 0-未验收 1-已通过 2-未通过")

    contract = relationship("Contract", foreign_keys=[contract_id])
    customer = relationship("Customer", foreign_keys=[customer_id])
    owner = relationship("User", foreign_keys=[owner_id])
    items = relationship("DeliveryItem", backref="delivery", cascade="all, delete-orphan")

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class DeliveryItem(BaseMixin, Base):
    __tablename__ = "delivery_item"
    __table_args__ = (
        Index('ix_delivery_item_delivery', 'delivery_id'),
    )

    delivery_id = Column(BigInteger, ForeignKey("delivery.id"), nullable=False, comment="交付ID")
    product_id = Column(BigInteger, ForeignKey("product.id"), comment="产品ID")
    product_name = Column(String(200), comment="产品名称")
    quantity = Column(Integer, comment="数量")
    delivered_quantity = Column(Integer, default=0, comment="已交付数量")
    remark = Column(String(500), comment="备注")

    product = relationship("Product", foreign_keys=[product_id])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class ContractPayment(BaseMixin, Base):
    __tablename__ = "contract_payment"

    contract_id = Column(BigInteger, ForeignKey("contract.id"), nullable=False, index=True, comment="合同ID")
    customer_id = Column(BigInteger, ForeignKey("customer.id"), comment="客户ID")
    amount = Column(DECIMAL(15, 2), nullable=False, comment="回款金额")
    payment_date = Column(Date, comment="回款日期")
    payment_method = Column(String(50), comment="付款方式 银行转账/现金/支票/其他")
    payment_no = Column(String(100), comment="付款流水号")
    remark = Column(Text, comment="备注")
    owner_id = Column(BigInteger, ForeignKey("user.id"), comment="录入人")

    customer = relationship("Customer", foreign_keys=[customer_id])
    owner = relationship("User", foreign_keys=[owner_id])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class FollowUp(BaseMixin, Base):
    __tablename__ = "follow_up"
    __table_args__ = (
        Index('ix_followup_customer_status', 'customer_id', 'status'),
    )

    customer_id = Column(BigInteger, ForeignKey("customer.id"), nullable=False, comment="客户ID")
    contract_id = Column(BigInteger, ForeignKey("contract.id"), comment="合同ID")
    follow_type = Column(String(50), comment="回访类型 电话/上门/邮件/微信")
    follow_time = Column(DateTime, comment="回访时间")
    follow_person = Column(BigInteger, ForeignKey("user.id"), comment="回访人")
    content = Column(Text, comment="回访内容")
    feedback = Column(Text, comment="客户反馈")
    next_follow_time = Column(DateTime, comment="下次回访时间")
    satisfaction = Column(Integer, comment="满意度 1-5")
    problem = Column(Text, comment="问题记录")
    resolution = Column(Text, comment="解决方案")
    status = Column(Integer, default=0, index=True, comment="状态 0-待回访 1-已回访 2-已解决")

    customer = relationship("Customer", foreign_keys=[customer_id])
    contract = relationship("Contract", foreign_keys=[contract_id])
    follower = relationship("User", foreign_keys=[follow_person])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class Renewal(BaseMixin, Base):
    __tablename__ = "renewal"
    __table_args__ = (
        Index('ix_renewal_contract_status', 'contract_id', 'status'),
    )

    contract_id = Column(BigInteger, ForeignKey("contract.id"), nullable=False, comment="原合同ID")
    customer_id = Column(BigInteger, ForeignKey("customer.id"), comment="客户ID")
    renewal_contract_no = Column(String(50), comment="续费合同编号")
    renewal_amount = Column(DECIMAL(15, 2), comment="续费金额")
    renewal_start_date = Column(Date, comment="续费开始日期")
    renewal_end_date = Column(Date, comment="续费结束日期")
    status = Column(Integer, default=0, index=True, comment="状态 0-待续费 1-续费中 2-已完成 3-已流失")
    reminder_date = Column(Date, comment="提醒日期")
    reminder_status = Column(Integer, default=0, comment="提醒状态 0-未提醒 1-已提醒")
    owner_id = Column(BigInteger, ForeignKey("user.id"), index=True, comment="负责人")
    remark = Column(Text, comment="备注")

    contract = relationship("Contract", foreign_keys=[contract_id])
    customer = relationship("Customer", foreign_keys=[customer_id])
    owner = relationship("User", foreign_keys=[owner_id])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class Reminder(BaseMixin, Base):
    __tablename__ = "reminder"
    __table_args__ = (
        Index('ix_reminder_owner_status', 'owner_id', 'status'),
        Index('ix_reminder_type_time', 'reminder_type', 'reminder_time'),
    )

    title = Column(String(200), nullable=False, comment="提醒标题")
    content = Column(Text, comment="提醒内容")
    reminder_time = Column(DateTime, nullable=False, comment="提醒时间")
    reminder_type = Column(String(50), comment="提醒类型 合同到期/回访/交付/续费/商机跟进")
    related_id = Column(BigInteger, comment="关联业务ID")
    related_type = Column(String(50), comment="关联业务类型")
    owner_id = Column(BigInteger, ForeignKey("user.id"), index=True, comment="负责人")
    status = Column(Integer, default=0, index=True, comment="状态 0-待提醒 1-已提醒 2-已完成 3-已忽略")
    is_recurring = Column(Boolean, default=False, comment="是否重复")
    recurring_rule = Column(String(100), comment="重复规则")

    owner = relationship("User", foreign_keys=[owner_id])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class Performance(BaseMixin, Base):
    __tablename__ = "performance"
    __table_args__ = (
        Index('ix_performance_owner_year_month', 'owner_id', 'year', 'month', unique=True),
    )

    owner_id = Column(BigInteger, ForeignKey("user.id"), nullable=False, comment="销售ID")
    year = Column(Integer, comment="年份")
    month = Column(Integer, comment="月份")
    target_amount = Column(DECIMAL(15, 2), comment="目标金额")
    contract_amount = Column(DECIMAL(15, 2), default=0, comment="合同金额")
    paid_amount = Column(DECIMAL(15, 2), default=0, comment="回款金额")
    contract_count = Column(Integer, default=0, comment="合同数量")
    customer_count = Column(Integer, default=0, comment="成交客户数")
    commission = Column(DECIMAL(15, 2), default=0, comment="提成")

    owner = relationship("User", foreign_keys=[owner_id])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class CostProfit(BaseMixin, Base):
    __tablename__ = "cost_profit"
    __table_args__ = (
        Index('ix_costprofit_owner_contract', 'owner_id', 'contract_id'),
    )

    contract_id = Column(BigInteger, ForeignKey("contract.id"), comment="合同ID")
    project_name = Column(String(200), comment="项目名称")
    revenue = Column(DECIMAL(15, 2), comment="收入")
    product_cost = Column(DECIMAL(15, 2), default=0, comment="产品成本")
    labor_cost = Column(DECIMAL(15, 2), default=0, comment="人工成本")
    other_cost = Column(DECIMAL(15, 2), default=0, comment="其他成本")
    total_cost = Column(DECIMAL(15, 2), default=0, comment="总成本")
    profit = Column(DECIMAL(15, 2), default=0, comment="利润")
    profit_rate = Column(Float, default=0, comment="利润率")
    owner_id = Column(BigInteger, ForeignKey("user.id"), index=True, comment="负责人")
    remark = Column(Text, comment="备注")

    contract = relationship("Contract", foreign_keys=[contract_id])
    owner = relationship("User", foreign_keys=[owner_id])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class CommissionRule(Base):
    __tablename__ = "commission_rule"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment="规则名称")
    rule_type = Column(String(20), default="fixed_rate", comment="提成类型 fixed_rate/fixed_amount/tiered")
    commission_value = Column(Float, default=0, comment="提成值(比例或金额)")
    scope = Column(String(20), default="all", comment="适用范围 all/product/customer")
    product_ids = Column(Text, comment="适用产品ID列表")
    customer_ids = Column(Text, comment="适用客户ID列表")
    tiers = Column(Text, default="[]", comment="阶梯规则JSON")
    status = Column(Integer, default=1, comment="状态 0-禁用 1-启用")
    remark = Column(Text, comment="备注")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")
    deleted_at = Column(DateTime, nullable=True, comment="删除时间")

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class ApprovalRequest(BaseMixin, Base):
    __tablename__ = "approval_request"
    __table_args__ = (
        Index('ix_approval_requester_status', 'requester_id', 'status'),
    )

    title = Column(String(200), nullable=False, comment="审批标题")
    content = Column(Text, comment="审批内容")
    request_type = Column(String(50), nullable=False, comment="审批类型 quotation/contract/discount/refund")
    related_id = Column(BigInteger, comment="关联业务ID")
    related_type = Column(String(50), comment="关联业务类型")
    requester_id = Column(BigInteger, ForeignKey("user.id"), nullable=False, comment="申请人ID")
    status = Column(Integer, default=0, index=True, comment="状态 0-待审批 1-已通过 2-已拒绝 3-已撤回")
    current_node = Column(Integer, default=0, comment="当前审批节点序号")
    approval_result = Column(Text, comment="审批结果")

    requester = relationship("User", foreign_keys=[requester_id])
    nodes = relationship("ApprovalNode", backref="request", cascade="all, delete-orphan")

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class ApprovalNode(BaseMixin, Base):
    __tablename__ = "approval_node"
    __table_args__ = (
        Index('ix_approval_node_request_approver', 'request_id', 'approver_id'),
    )

    request_id = Column(BigInteger, ForeignKey("approval_request.id"), nullable=False, comment="审批申请ID")
    node_name = Column(String(100), comment="节点名称")
    approver_id = Column(BigInteger, ForeignKey("user.id"), nullable=False, comment="审批人ID")
    node_order = Column(Integer, nullable=False, comment="节点顺序")
    status = Column(Integer, default=0, index=True, comment="状态 0-待审批 1-已通过 2-已拒绝")
    approval_time = Column(DateTime, comment="审批时间")
    remark = Column(Text, comment="审批意见")

    approver = relationship("User", foreign_keys=[approver_id])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class NotificationLog(BaseMixin, Base):
    __tablename__ = "notification_log"
    __table_args__ = (
        Index('ix_notification_user_type', 'user_id', 'type'),
    )

    type = Column(String(50), nullable=False, comment="通知类型 sms/email/wechat")
    target = Column(String(200), nullable=False, comment="接收目标")
    content = Column(Text, comment="通知内容")
    status = Column(Integer, default=0, comment="状态 0-失败 1-成功")
    user_id = Column(BigInteger, ForeignKey("user.id"), comment="发送人ID")
    response_data = Column(Text, comment="响应数据")

    sender = relationship("User", foreign_keys=[user_id])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}


class OperationLog(BaseMixin, Base):
    __tablename__ = "operation_log"
    __table_args__ = (
        Index('ix_operation_log_user', 'user_id'),
        Index('ix_operation_log_path_time', 'path', 'create_time'),
    )

    user_id = Column(BigInteger, ForeignKey("user.id"), comment="操作用户ID")
    username = Column(String(50), comment="操作用户名")
    operation = Column(String(100), comment="操作类型")
    method = Column(String(10), comment="请求方法")
    path = Column(String(200), comment="请求路径")
    ip = Column(String(50), comment="IP地址")
    request_data = Column(Text, comment="请求参数")
    response_data = Column(Text, comment="响应数据")
    status = Column(Integer, default=1, comment="状态 0-失败 1-成功")
    execution_time = Column(Integer, comment="执行时间(ms)")
    error_message = Column(Text, comment="错误信息")
    error_trace = Column(Text, comment="错误堆栈跟踪")
    remark = Column(Text, comment="备注")

    user = relationship("User", foreign_keys=[user_id])

    def to_dict(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}

from app.models.task import Task, TaskFollowRecord
from app.models.knowledge import KnowledgeArticle, KnowledgeComment
from app.models.competitor import Competitor, OpportunityCompetitor
from app.models.sales_target import SalesTarget
from app.models.inventory import ProductInventory
from app.models.approval import ApprovalWorkflow, ApprovalRecord, ApprovalHistory
from app.models.enhanced_models import ContractPaymentPlan, CustomerHealthScore, ChurnAnalysis, DeliveryPhase, Notification
from app.models.all_enhanced_core_models import (
    LeadEnhanced, OpportunityEnhanced, ContractEnhanced, DeliveryEnhanced,
    FollowUpEnhanced, RenewalEnhanced, QuotationEnhanced, ReminderEnhanced
)
from app.models.code_rule import CodeRuleConfig, CodeSequence
from app.models.customer_field_config import CustomerFieldConfig
