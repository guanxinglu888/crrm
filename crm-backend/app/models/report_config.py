"""
报表自定义配置表
支持查询条件、表格字段、表单弹窗的自定义配置
"""

from datetime import datetime
from sqlalchemy import Column, String, Text, Integer, DateTime, JSON
from app.models.base import BaseMixin
from app.core.database import Base


class ReportConfig(BaseMixin, Base):
    """报表自定义配置表"""
    __tablename__ = "report_config"

    config_name = Column(String(200), nullable=False, comment="配置名称")
    config_code = Column(String(100), unique=True, nullable=False, comment="配置编码（关联模块）")
    module_type = Column(String(50), nullable=False, comment="模块类型: lead/customer/opportunity/contract等")
    config_type = Column(String(50), default="custom", comment="配置类型: system/custom")
    
    # 查询条件配置 (JSON)
    search_fields = Column(JSON, comment="查询条件字段配置")
    
    # 表格列配置 (JSON)
    table_columns = Column(JSON, comment="表格列配置")
    
    # 表单弹窗配置 (JSON)
    form_fields = Column(JSON, comment="新增/编辑表单字段配置")
    
    # 其他配置
    is_default = Column(Integer, default=0, comment="是否默认配置: 0-否 1-是")
    is_active = Column(Integer, default=1, comment="是否启用: 0-禁用 1-启用")
    description = Column(Text, comment="配置描述")
    created_by = Column(Integer, comment="创建人ID")
    updated_by = Column(Integer, comment="更新人ID")

    def to_dict(self):
        return {
            "id": self.id,
            "config_name": self.config_name,
            "config_code": self.config_code,
            "module_type": self.module_type,
            "config_type": self.config_type,
            "search_fields": self.search_fields or [],
            "table_columns": self.table_columns or [],
            "form_fields": self.form_fields or [],
            "is_default": self.is_default,
            "is_active": self.is_active,
            "description": self.description,
            "created_by": self.created_by,
            "updated_by": self.updated_by,
            "create_time": self.create_time.strftime("%Y-%m-%d %H:%M:%S") if self.create_time else None,
            "update_time": self.update_time.strftime("%Y-%m-%d %H:%M:%S") if self.update_time else None
        }


# 默认配置模板
DEFAULT_REPORT_CONFIGS = [
    {
        "config_name": "线索列表默认配置",
        "config_code": "lead_list_default",
        "module_type": "lead",
        "config_type": "system",
        "is_default": 1,
        "is_active": 1,
        "description": "线索列表页面默认配置",
        "search_fields": [
            {"field": "keyword", "label": "关键词", "type": "input", "placeholder": "搜索企业名称/联系人/电话", "width": 280, "visible": True},
            {"field": "source", "label": "来源", "type": "select", "options": ["网络推广", "电话咨询", "客户介绍", "展会活动", "自主开发"], "width": 120, "visible": True},
            {"field": "level", "label": "等级", "type": "select", "options": ["A", "B", "C", "D"], "width": 100, "visible": True},
            {"field": "status", "label": "状态", "type": "select", "options": [{"label": "新建", "value": 0}, {"label": "已联系", "value": 1}, {"label": "已转化", "value": 2}, {"label": "无效", "value": 3}], "width": 120, "visible": True}
        ],
        "table_columns": [
            {"prop": "company_name", "label": "企业名称", "min_width": 180, "sortable": True, "fixed": False, "visible": True, "show_overflow_tooltip": True},
            {"prop": "contact_person", "label": "联系人", "width": 100, "sortable": False, "fixed": False, "visible": True},
            {"prop": "phone", "label": "电话", "width": 140, "sortable": False, "fixed": False, "visible": True},
            {"prop": "email", "label": "邮箱", "width": 170, "sortable": False, "fixed": False, "visible": True, "show_overflow_tooltip": True},
            {"prop": "position", "label": "职位", "width": 100, "sortable": False, "fixed": False, "visible": True},
            {"prop": "source", "label": "来源", "width": 110, "sortable": False, "fixed": False, "visible": True},
            {"prop": "level", "label": "等级", "width": 70, "sortable": False, "fixed": False, "visible": True, "tag_type": "level"},
            {"prop": "status", "label": "状态", "width": 90, "sortable": False, "fixed": False, "visible": True, "tag_type": "status"},
            {"prop": "owner_id", "label": "负责人", "width": 100, "sortable": False, "fixed": False, "visible": True, "formatter": "ownerName"},
            {"prop": "industry", "label": "行业", "width": 90, "sortable": False, "fixed": False, "visible": True},
            {"prop": "province", "label": "省份", "width": 80, "sortable": False, "fixed": False, "visible": True},
            {"prop": "last_contact_time", "label": "最后联系", "width": 160, "sortable": True, "fixed": False, "visible": True, "formatter": "lastContact"},
            {"prop": "create_time", "label": "创建时间", "width": 165, "sortable": True, "fixed": False, "visible": True}
        ],
        "form_fields": [
            {"field": "company_name", "label": "企业名称", "type": "input", "span": 12, "required": True, "rules": [{"required": True, "message": "请输入企业名称"}], "visible": True},
            {"field": "contact_person", "label": "联系人", "type": "input", "span": 12, "required": False, "visible": True},
            {"field": "phone", "label": "电话", "type": "input", "span": 12, "required": False, "visible": True},
            {"field": "email", "label": "邮箱", "type": "input", "span": 12, "required": False, "rules": [{"type": "email", "message": "请输入正确的邮箱格式"}], "visible": True},
            {"field": "position", "label": "职位", "type": "input", "span": 12, "required": False, "visible": True},
            {"field": "source", "label": "来源", "type": "select", "span": 12, "required": False, "options": ["网络推广", "电话咨询", "客户介绍", "展会活动", "自主开发"], "visible": True},
            {"field": "level", "label": "等级", "type": "select", "span": 12, "required": False, "options": ["A", "B", "C", "D"], "visible": True},
            {"field": "industry", "label": "行业", "type": "input", "span": 12, "required": False, "visible": True},
            {"field": "province", "label": "省份", "type": "input", "span": 12, "required": False, "visible": True},
            {"field": "city", "label": "城市", "type": "input", "span": 12, "required": False, "visible": True},
            {"field": "address", "label": "地址", "type": "input", "span": 24, "required": False, "visible": True},
            {"field": "remark", "label": "备注", "type": "textarea", "span": 24, "required": False, "rows": 3, "visible": True}
        ]
    },
    {
        "config_name": "客户列表默认配置",
        "config_code": "customer_list_default",
        "module_type": "customer",
        "config_type": "system",
        "is_default": 1,
        "is_active": 1,
        "description": "客户列表页面默认配置",
        "search_fields": [
            {"field": "keyword", "label": "关键词", "type": "input", "placeholder": "搜索客户名称/联系人/电话", "width": 280, "visible": True},
            {"field": "level", "label": "客户等级", "type": "select", "options": ["A", "B", "C", "D"], "width": 120, "visible": True},
            {"field": "industry", "label": "行业", "type": "input", "width": 150, "visible": True},
            {"field": "status", "label": "状态", "type": "select", "options": [{"label": "潜在", "value": 0}, {"label": "正式", "value": 1}, {"label": "流失", "value": 2}], "width": 120, "visible": True}
        ],
        "table_columns": [
            {"prop": "customer_name", "label": "客户名称", "min_width": 180, "sortable": True, "fixed": False, "visible": True, "show_overflow_tooltip": True},
            {"prop": "contact_person", "label": "联系人", "width": 100, "sortable": False, "fixed": False, "visible": True},
            {"prop": "phone", "label": "电话", "width": 140, "sortable": False, "fixed": False, "visible": True},
            {"prop": "email", "label": "邮箱", "width": 170, "sortable": False, "fixed": False, "visible": True},
            {"prop": "level", "label": "等级", "width": 70, "sortable": False, "fixed": False, "visible": True, "tag_type": "level"},
            {"prop": "industry", "label": "行业", "width": 90, "sortable": False, "fixed": False, "visible": True},
            {"prop": "address", "label": "地址", "width": 200, "sortable": False, "fixed": False, "visible": True, "show_overflow_tooltip": True},
            {"prop": "total_amount", "label": "累计金额", "width": 120, "sortable": True, "fixed": False, "visible": True, "formatter": "amount"},
            {"prop": "last_contact_time", "label": "最后联系", "width": 160, "sortable": True, "fixed": False, "visible": True},
            {"prop": "create_time", "label": "创建时间", "width": 165, "sortable": True, "fixed": False, "visible": True}
        ],
        "form_fields": [
            {"field": "customer_name", "label": "客户名称", "type": "input", "span": 12, "required": True, "rules": [{"required": True, "message": "请输入客户名称"}], "visible": True},
            {"field": "contact_person", "label": "联系人", "type": "input", "span": 12, "required": False, "visible": True},
            {"field": "phone", "label": "电话", "type": "input", "span": 12, "required": False, "visible": True},
            {"field": "email", "label": "邮箱", "type": "input", "span": 12, "required": False, "visible": True},
            {"field": "level", "label": "等级", "type": "select", "span": 12, "required": False, "options": ["A", "B", "C", "D"], "visible": True},
            {"field": "industry", "label": "行业", "type": "input", "span": 12, "required": False, "visible": True},
            {"field": "address", "label": "地址", "type": "input", "span": 24, "required": False, "visible": True},
            {"field": "remark", "label": "备注", "type": "textarea", "span": 24, "required": False, "rows": 3, "visible": True}
        ]
    },
    {
        "config_name": "商机列表默认配置",
        "config_code": "opportunity_list_default",
        "module_type": "opportunity",
        "config_type": "system",
        "is_default": 1,
        "is_active": 1,
        "description": "商机列表页面默认配置",
        "search_fields": [
            {"field": "keyword", "label": "关键词", "type": "input", "placeholder": "搜索商机名称/产品信息", "width": 280, "visible": True},
            {"field": "stage", "label": "阶段", "type": "select", "options": ["初步接触", "需求确认", "方案报价", "谈判审核", "赢单", "输单"], "width": 130, "visible": True},
            {"field": "status", "label": "状态", "type": "select", "options": [{"label": "进行中", "value": 0}, {"label": "已成交", "value": 1}, {"label": "已关闭", "value": 2}], "width": 120, "visible": True},
            {"field": "amount_min", "label": "最小金额", "type": "number", "placeholder": "¥", "width": 140, "visible": True},
            {"field": "amount_max", "label": "最大金额", "type": "number", "placeholder": "¥", "width": 140, "visible": True}
        ],
        "table_columns": [
            {"prop": "name", "label": "商机名称", "min_width": 180, "sortable": True, "fixed": False, "visible": True, "show_overflow_tooltip": True},
            {"prop": "customer_id", "label": "客户", "width": 150, "sortable": False, "fixed": False, "visible": True, "formatter": "customerName"},
            {"prop": "amount", "label": "预计金额", "width": 130, "sortable": True, "fixed": False, "visible": True, "formatter": "amount"},
            {"prop": "stage", "label": "阶段", "width": 110, "sortable": False, "fixed": False, "visible": True, "tag_type": "stage"},
            {"prop": "status", "label": "状态", "width": 90, "sortable": False, "fixed": False, "visible": True, "tag_type": "status"},
            {"prop": "win_rate", "label": "赢单率", "width": 90, "sortable": False, "fixed": False, "visible": True},
            {"prop": "expected_close_date", "label": "预计成交日期", "width": 140, "sortable": True, "fixed": False, "visible": True},
            {"prop": "owner_name", "label": "负责人", "width": 100, "sortable": False, "fixed": False, "visible": True},
            {"prop": "create_time", "label": "创建时间", "width": 165, "sortable": True, "fixed": False, "visible": True}
        ],
        "form_fields": [
            {"field": "name", "label": "商机名称", "type": "input", "span": 12, "required": True, "rules": [{"required": True, "message": "请输入商机名称"}], "visible": True},
            {"field": "customer_id", "label": "客户", "type": "select", "span": 12, "required": True, "filterable": True, "visible": True},
            {"field": "amount", "label": "预计金额", "type": "number", "span": 12, "required": True, "precision": 2, "visible": True},
            {"field": "stage", "label": "阶段", "type": "select", "span": 12, "required": True, "options": ["初步接触", "需求确认", "方案报价", "谈判审核"], "visible": True},
            {"field": "expected_close_date", "label": "预计成交日期", "type": "date", "span": 12, "required": False, "visible": True},
            {"field": "win_rate", "label": "赢单率(%)", "type": "number", "span": 12, "required": False, "min": 0, "max": 100, "visible": True},
            {"field": "product_desc", "label": "产品描述", "type": "textarea", "span": 24, "required": False, "rows": 3, "visible": True},
            {"field": "remark", "label": "备注", "type": "textarea", "span": 24, "required": False, "rows": 3, "visible": True}
        ]
    },
    {
        "config_name": "合同列表默认配置",
        "config_code": "contract_list_default",
        "module_type": "contract",
        "config_type": "system",
        "is_default": 1,
        "is_active": 1,
        "description": "合同列表页面默认配置",
        "search_fields": [
            {"field": "keyword", "label": "关键词", "type": "input", "placeholder": "搜索合同编号/名称", "width": 250, "visible": True},
            {"field": "status", "label": "状态", "type": "select", "options": [{"label": "草稿", "value": 0}, {"label": "执行中", "value": 1}, {"label": "已完成", "value": 2}, {"label": "已终止", "value": 3}], "width": 120, "visible": True},
            {"field": "contract_type", "label": "类型", "type": "select", "options": ["销售合同", "服务合同", "租赁合同", "其他"], "width": 120, "visible": True},
            {"field": "sign_date_start", "label": "签订日期起", "type": "date", "width": 150, "visible": True},
            {"field": "sign_date_end", "label": "签订日期止", "type": "date", "width": 150, "visible": True}
        ],
        "table_columns": [
            {"prop": "contract_no", "label": "合同编号", "width": 160, "sortable": True, "fixed": "left", "visible": True},
            {"prop": "contract_name", "label": "合同名称", "min_width": 180, "sortable": False, "fixed": False, "visible": True, "show_overflow_tooltip": True},
            {"prop": "customer_id", "label": "客户", "width": 150, "sortable": False, "fixed": False, "visible": True, "formatter": "customerName"},
            {"prop": "contract_type", "label": "类型", "width": 100, "sortable": False, "fixed": False, "visible": True, "tag_type": "contractType"},
            {"prop": "amount", "label": "合同金额", "width": 130, "sortable": True, "fixed": False, "visible": True, "formatter": "amount"},
            {"prop": "paid_amount", "label": "已回款", "width": 120, "sortable": True, "fixed": False, "visible": True},
            {"prop": "status", "label": "状态", "width": 90, "sortable": False, "fixed": False, "visible": True, "tag_type": "status"},
            {"prop": "sign_date", "label": "签订日期", "width": 120, "sortable": True, "fixed": False, "visible": True},
            {"prop": "start_date", "label": "开始日期", "width": 120, "sortable": True, "fixed": False, "visible": True},
            {"prop": "end_date", "label": "到期日期", "width": 120, "sortable": True, "fixed": False, "visible": True},
            {"prop": "owner_name", "label": "负责人", "width": 100, "sortable": False, "fixed": False, "visible": True},
            {"prop": "create_time", "label": "创建时间", "width": 165, "sortable": True, "fixed": False, "visible": True}
        ],
        "form_fields": [
            {"field": "contract_name", "label": "合同名称", "type": "input", "span": 12, "required": True, "rules": [{"required": True, "message": "请输入合同名称"}], "visible": True},
            {"field": "customer_id", "label": "客户", "type": "select", "span": 12, "required": True, "filterable": True, "visible": True},
            {"field": "contract_type", "label": "合同类型", "type": "select", "span": 12, "required": True, "options": ["销售合同", "服务合同", "租赁合同", "其他"], "visible": True},
            {"field": "amount", "label": "合同金额", "type": "number", "span": 12, "required": True, "precision": 2, "visible": True},
            {"field": "sign_date", "label": "签订日期", "type": "date", "span": 12, "required": True, "visible": True},
            {"field": "start_date", "label": "生效日期", "type": "date", "span": 12, "required": True, "visible": True},
            {"field": "end_date", "label": "到期日期", "type": "date", "span": 12, "required": True, "visible": True},
            {"field": "payment_terms", "label": "付款条款", "type": "textarea", "span": 24, "required": False, "rows": 3, "visible": True},
            {"field": "remark", "label": "备注", "type": "textarea", "span": 24, "required": False, "rows": 3, "visible": True}
        ]
    },
    {
        "config_name": "报价列表默认配置",
        "config_code": "quotation_list_default",
        "module_type": "quotation",
        "config_type": "system",
        "is_default": 1,
        "is_active": 1,
        "description": "报价管理页面默认配置",
        "search_fields": [
            {"field": "keyword", "label": "关键词", "type": "input", "placeholder": "搜索报价编号/名称/客户", "width": 280, "visible": True},
            {"field": "status", "label": "状态", "type": "select", "options": [{"label": "草稿", "value": 0}, {"label": "已发送", "value": 1}, {"label": "已接受", "value": 2}, {"label": "已拒绝", "value": 3}, {"label": "已过期", "value": 4}], "width": 120, "visible": True},
            {"field": "amount_min", "label": "最小金额", "type": "number", "placeholder": "¥", "width": 140, "visible": True},
            {"field": "amount_max", "label": "最大金额", "type": "number", "placeholder": "¥", "width": 140, "visible": True}
        ],
        "table_columns": [
            {"prop": "quotation_no", "label": "报价编号", "width": 150, "sortable": True, "fixed": "left", "visible": True},
            {"prop": "customer_id", "label": "客户", "width": 150, "sortable": False, "fixed": False, "visible": True, "formatter": "customerName"},
            {"prop": "total_amount", "label": "总金额", "width": 130, "sortable": True, "fixed": False, "visible": True, "formatter": "amount"},
            {"prop": "discount_rate", "label": "折扣率", "width": 100, "sortable": False, "fixed": False, "visible": True},
            {"prop": "status", "label": "状态", "width": 100, "sortable": False, "fixed": False, "visible": True, "tag_type": "status"},
            {"prop": "valid_until", "label": "有效期至", "width": 120, "sortable": True, "fixed": False, "visible": True},
            {"prop": "create_time", "label": "创建时间", "width": 165, "sortable": True, "fixed": False, "visible": True}
        ],
        "form_fields": [
            {"field": "quotation_name", "label": "报价名称", "type": "input", "span": 12, "required": True, "rules": [{"required": True, "message": "请输入报价名称"}], "visible": True},
            {"field": "customer_id", "label": "客户", "type": "select", "span": 12, "required": True, "filterable": True, "visible": True},
            {"field": "total_amount", "label": "总金额", "type": "number", "span": 12, "required": True, "precision": 2, "visible": True},
            {"field": "discount_rate", "label": "折扣率(%)", "type": "number", "span": 12, "required": False, "min": 0, "max": 100, "visible": True},
            {"field": "valid_until", "label": "有效期至", "type": "date", "span": 12, "required": False, "visible": True},
            {"field": "remark", "label": "备注", "type": "textarea", "span": 24, "required": False, "rows": 3, "visible": True}
        ]
    },
    {
        "config_name": "交付项目默认配置",
        "config_code": "delivery_list_default",
        "module_type": "delivery",
        "config_type": "system",
        "is_default": 1,
        "is_active": 1,
        "description": "交付管理页面默认配置",
        "search_fields": [
            {"field": "keyword", "label": "关键词", "type": "input", "placeholder": "搜索交付编号/项目名称", "width": 250, "visible": True},
            {"field": "manager_id", "label": "项目经理", "type": "select", "options": [], "width": 140, "visible": True},
            {"field": "status", "label": "状态", "type": "select", "options": [{"label": "待交付", "value": 0}, {"label": "部分交付", "value": 1}, {"label": "全部交付", "value": 2}, {"label": "已验收", "value": 3}], "width": 120, "visible": True},
            {"field": "priority", "label": "优先级", "type": "select", "options": ["高", "中", "低"], "width": 110, "visible": True},
            {"field": "date_range", "label": "计划日期", "type": "daterange", "width": 260, "visible": True}
        ],
        "table_columns": [
            {"prop": "delivery_no", "label": "交付编号", "width": 150, "sortable": True, "fixed": "left", "visible": True},
            {"prop": "project_name", "label": "项目名称", "min_width": 160, "sortable": False, "fixed": False, "visible": True, "show_overflow_tooltip": True},
            {"prop": "customer_id", "label": "客户", "width": 140, "sortable": False, "fixed": False, "visible": True, "formatter": "customerName"},
            {"prop": "manager_name", "label": "项目经理", "width": 110, "sortable": False, "fixed": False, "visible": True},
            {"prop": "contract_id", "label": "关联合同", "width": 120, "sortable": False, "fixed": False, "visible": True},
            {"prop": "status", "label": "状态", "width": 100, "sortable": False, "fixed": False, "visible": True, "tag_type": "status"},
            {"prop": "priority", "label": "优先级", "width": 90, "sortable": False, "fixed": False, "visible": True, "tag_type": "priority"},
            {"prop": "plan_start_date", "label": "计划开始", "width": 120, "sortable": True, "fixed": False, "visible": True},
            {"prop": "plan_end_date", "label": "计划结束", "width": 120, "sortable": True, "fixed": False, "visible": True},
            {"prop": "progress", "label": "进度%", "width": 90, "sortable": False, "fixed": False, "visible": True},
            {"prop": "create_time", "label": "创建时间", "width": 165, "sortable": True, "fixed": False, "visible": True}
        ],
        "form_fields": [
            {"field": "project_name", "label": "项目名称", "type": "input", "span": 12, "required": True, "rules": [{"required": True, "message": "请输入项目名称"}], "visible": True},
            {"field": "customer_id", "label": "客户", "type": "select", "span": 12, "required": True, "filterable": True, "visible": True},
            {"field": "contract_id", "label": "关联合同", "type": "select", "span": 12, "required": False, "filterable": True, "visible": True},
            {"field": "manager_id", "label": "项目经理", "type": "select", "span": 12, "required": False, "filterable": True, "visible": True},
            {"field": "priority", "label": "优先级", "type": "select", "span": 12, "required": False, "options": ["高", "中", "低"], "visible": True},
            {"field": "plan_start_date", "label": "计划开始日期", "type": "date", "span": 12, "required": True, "visible": True},
            {"field": "plan_end_date", "label": "计划结束日期", "type": "date", "span": 12, "required": True, "visible": True},
            {"field": "description", "label": "项目描述", "type": "textarea", "span": 24, "required": False, "rows": 3, "visible": True},
            {"field": "remark", "label": "备注", "type": "textarea", "span": 24, "required": False, "rows": 3, "visible": True}
        ]
    },
    {
        "config_name": "续费管理默认配置",
        "config_code": "renewal_list_default",
        "module_type": "renewal",
        "config_type": "system",
        "is_default": 1,
        "is_active": 1,
        "description": "续费管理页面默认配置",
        "search_fields": [
            {"field": "keyword", "label": "关键词", "type": "input", "placeholder": "搜索客户名称/合同编号", "width": 280, "visible": True},
            {"field": "status", "label": "状态", "type": "select", "options": [{"label": "待联系", "value": 0}, {"label": "已报价", "value": 1}, {"label": "已确认", "value": 2}, {"label": "已签约", "value": 3}, {"label": "已流失", "value": 4}], "width": 120, "visible": True},
            {"field": "expire_date_start", "label": "到期日起", "type": "date", "width": 150, "visible": True},
            {"field": "expire_date_end", "label": "到期日止", "type": "date", "width": 150, "visible": True},
            {"field": "amount_min", "label": "最小金额", "type": "number", "placeholder": "¥", "width": 140, "visible": True}
        ],
        "table_columns": [
            {"prop": "customer_name", "label": "客户名称", "min_width": 160, "sortable": True, "fixed": False, "visible": True, "show_overflow_tooltip": True, "link": True},
            {"prop": "original_contract_no", "label": "原合同编号", "width": 150, "sortable": False, "fixed": False, "visible": True},
            {"prop": "original_expire_date", "label": "原到期日", "width": 120, "sortable": True, "fixed": False, "visible": True},
            {"prop": "renewal_amount", "label": "续费金额", "width": 130, "sortable": True, "fixed": False, "visible": True, "formatter": "amount"},
            {"prop": "new_expire_date", "label": "新到期日", "width": 120, "sortable": True, "fixed": False, "visible": True},
            {"prop": "status", "label": "状态", "width": 100, "sortable": False, "fixed": False, "visible": True, "tag_type": "status"},
            {"prop": "days_left", "label": "剩余天数", "width": 100, "sortable": False, "fixed": False, "visible": True},
            {"prop": "owner_name", "label": "负责人", "width": 100, "sortable": False, "fixed": False, "visible": True},
            {"prop": "create_time", "label": "创建时间", "width": 165, "sortable": True, "fixed": False, "visible": True}
        ],
        "form_fields": [
            {"field": "customer_id", "label": "客户", "type": "select", "span": 12, "required": True, "filterable": True, "visible": True},
            {"field": "original_contract_id", "label": "原合同", "type": "select", "span": 12, "required": True, "filterable": True, "visible": True},
            {"field": "renewal_amount", "label": "续费金额", "type": "number", "span": 12, "required": True, "precision": 2, "visible": True},
            {"field": "new_expire_date", "label": "新到期日", "type": "date", "span": 12, "required": False, "visible": True},
            {"field": "discount_rate", "label": "折扣率(%)", "type": "number", "span": 12, "required": False, "min": 0, "max": 100, "visible": True},
            {"field": "remark", "label": "备注", "type": "textarea", "span": 24, "required": False, "rows": 3, "visible": True}
        ]
    },
    {
        "config_name": "回访跟进默认配置",
        "config_code": "followup_list_default",
        "module_type": "followup",
        "config_type": "system",
        "is_default": 1,
        "is_active": 1,
        "description": "客户回访管理页面默认配置",
        "search_fields": [
            {"field": "keyword", "label": "关键词", "type": "input", "placeholder": "搜索客户名称/联系人", "width": 280, "visible": True},
            {"field": "followup_type", "label": "回访类型", "type": "select", "options": ["电话", "上门", "微信", "邮件"], "width": 120, "visible": True},
            {"field": "status", "label": "状态", "type": "select", "options": [{"label": "待回访", "value": 0}, {"label": "已完成", "value": 1}, {"label": "已取消", "value": 2}], "width": 120, "visible": True},
            {"field": "plan_date_start", "label": "计划日期起", "type": "date", "width": 150, "visible": True},
            {"field": "plan_date_end", "label": "计划日期止", "type": "date", "width": 150, "visible": True}
        ],
        "table_columns": [
            {"prop": "customer_name", "label": "客户名称", "min_width": 160, "sortable": True, "fixed": False, "visible": True, "show_overflow_tooltip": True, "link": True},
            {"prop": "contact_person", "label": "联系人", "width": 100, "sortable": False, "fixed": False, "visible": True},
            {"prop": "contact_phone", "label": "联系方式", "width": 130, "sortable": False, "fixed": False, "visible": True},
            {"prop": "followup_type", "label": "回访类型", "width": 110, "sortable": False, "fixed": False, "visible": True, "tag_type": "followupType"},
            {"prop": "purpose", "label": "回访目的", "width": 150, "sortable": False, "fixed": False, "visible": True, "show_overflow_tooltip": True},
            {"prop": "plan_time", "label": "计划时间", "width": 160, "sortable": True, "fixed": False, "visible": True},
            {"prop": "actual_time", "label": "实际时间", "width": 160, "sortable": False, "fixed": False, "visible": True},
            {"prop": "status", "label": "状态", "width": 90, "sortable": False, "fixed": False, "visible": True, "tag_type": "status"},
            {"prop": "result_summary", "label": "结果摘要", "width": 180, "sortable": False, "fixed": False, "visible": True, "show_overflow_tooltip": True},
            {"prop": "owner_name", "label": "负责人", "width": 100, "sortable": False, "fixed": False, "visible": True}
        ],
        "form_fields": [
            {"field": "customer_id", "label": "客户", "type": "select", "span": 12, "required": True, "filterable": True, "visible": True},
            {"field": "contact_person", "label": "联系人", "type": "input", "span": 12, "required": True, "visible": True},
            {"field": "contact_phone", "label": "联系方式", "type": "input", "span": 12, "required": False, "visible": True},
            {"field": "followup_type", "label": "回访类型", "type": "select", "span": 12, "required": True, "options": ["电话", "上门", "微信", "邮件"], "visible": True},
            {"field": "purpose", "label": "回访目的", "type": "input", "span": 12, "required": False, "visible": True},
            {"field": "plan_time", "label": "计划时间", "type": "datetime", "span": 12, "required": True, "visible": True},
            {"field": "remark", "label": "备注", "type": "textarea", "span": 24, "required": False, "rows": 3, "visible": True}
        ]
    },
    {
        "config_name": "日程提醒默认配置",
        "config_code": "reminder_list_default",
        "module_type": "reminder",
        "config_type": "system",
        "is_default": 1,
        "is_active": 1,
        "description": "日程提醒管理页面默认配置",
        "search_fields": [
            {"field": "keyword", "label": "关键词", "type": "input", "placeholder": "搜索提醒标题/内容", "width": 280, "visible": True},
            {"field": "reminder_type", "label": "提醒类型", "type": "select", "options": ["跟进", "会议", "任务", "合同", "生日", "其他"], "width": 120, "visible": True},
            {"field": "priority", "label": "优先级", "type": "select", "options": ["高", "中", "低"], "width": 100, "visible": True},
            {"field": "status", "label": "状态", "type": "select", "options": [{"label": "待处理", "value": 0}, {"label": "已完成", "value": 1}, {"label": "已过期", "value": 2}], "width": 120, "visible": True},
            {"field": "remind_time_start", "label": "提醒时间起", "type": "date", "width": 150, "visible": True},
            {"field": "remind_time_end", "label": "提醒时间止", "type": "date", "width": 150, "visible": True}
        ],
        "table_columns": [
            {"prop": "title", "label": "提醒标题", "min_width": 180, "sortable": True, "fixed": False, "visible": True, "show_overflow_tooltip": True},
            {"prop": "reminder_type", "label": "提醒类型", "width": 110, "sortable": False, "fixed": False, "visible": True, "tag_type": "reminderType"},
            {"prop": "priority", "label": "优先级", "width": 90, "sortable": False, "fixed": False, "visible": True, "tag_type": "priority"},
            {"prop": "related_object", "label": "关联对象", "width": 140, "sortable": False, "fixed": False, "visible": True},
            {"prop": "remind_time", "label": "提醒时间", "width": 160, "sortable": True, "fixed": False, "visible": True},
            {"prop": "repeat_rule", "label": "重复规则", "width": 110, "sortable": False, "fixed": False, "visible": True},
            {"prop": "status", "label": "状态", "width": 90, "sortable": False, "fixed": False, "visible": True, "tag_type": "status"},
            {"prop": "owner_name", "label": "负责人", "width": 100, "sortable": False, "fixed": False, "visible": True},
            {"prop": "create_time", "label": "创建时间", "width": 165, "sortable": True, "fixed": False, "visible": True}
        ],
        "form_fields": [
            {"field": "title", "label": "提醒标题", "type": "input", "span": 12, "required": True, "rules": [{"required": True, "message": "请输入提醒标题"}], "visible": True},
            {"field": "content", "label": "提醒内容", "type": "textarea", "span": 24, "required": False, "rows": 2, "visible": True},
            {"field": "reminder_type", "label": "提醒类型", "type": "select", "span": 12, "required": True, "options": ["跟进", "会议", "任务", "合同", "生日", "其他"], "visible": True},
            {"field": "priority", "label": "优先级", "type": "select", "span": 12, "required": False, "options": ["高", "中", "低"], "visible": True},
            {"field": "remind_time", "label": "提醒时间", "type": "datetime", "span": 12, "required": True, "visible": True},
            {"field": "repeat_rule", "label": "重复规则", "type": "select", "span": 12, "required": False, "options": ["不重复", "每天", "每周", "每月", "每年"], "visible": True},
            {"field": "related_object", "label": "关联对象", "type": "input", "span": 12, "required": False, "visible": True},
            {"field": "owner_id", "label": "负责人", "type": "select", "span": 12, "required": False, "filterable": True, "visible": True},
            {"field": "remark", "label": "备注", "type": "textarea", "span": 24, "required": False, "rows": 3, "visible": True}
        ]
    },
    {
        "config_name": "公海客户默认配置",
        "config_code": "sea_customer_list_default",
        "module_type": "sea_customer",
        "config_type": "system",
        "is_default": 1,
        "is_active": 1,
        "description": "公海客户管理页面默认配置（支持按年份/月份查询）",
        "search_fields": [
            {"field": "keyword", "label": "关键词", "type": "input", "placeholder": "搜索企业名称/联系人/电话", "width": 300, "visible": True},
            {"field": "industry", "label": "行业", "type": "select", "options": ["IT/互联网", "制造业", "金融", "教育", "医疗", "房地产", "其他"], "width": 130, "visible": True},
            {"field": "level", "label": "等级", "type": "select", "options": ["A", "B", "C", "D"], "width": 100, "visible": True},
            {"field": "province", "label": "省份", "type": "input", "placeholder": "输入省份", "width": 120, "visible": True},
            {"field": "business_status", "label": "经营状态", "type": "select", "options": ["存续", "在业", "注销", "吊销", "迁出"], "width": 120, "visible": True}
        ],
        "table_columns": [
            {"prop": "company_name", "label": "企业名称", "min_width": 200, "sortable": True, "fixed": False, "visible": True, "show_overflow_tooltip": True, "link": True},
            {"prop": "contact_status", "label": "联系状态", "width": 120, "sortable": False, "fixed": False, "visible": True},
            {"prop": "legal_person", "label": "法定代表人", "width": 120, "sortable": False, "fixed": False, "visible": True},
            {"prop": "contact_person", "label": "联系人", "width": 100, "sortable": False, "fixed": False, "visible": True},
            {"prop": "phone", "label": "电话", "width": 140, "sortable": False, "fixed": False, "visible": True},
            {"prop": "industry", "label": "行业", "width": 110, "sortable": False, "fixed": False, "visible": True},
            {"prop": "level", "label": "等级", "width": 70, "sortable": False, "fixed": False, "visible": True, "tag_type": "level"},
            {"prop": "registered_capital", "label": "注册资本", "width": 120, "sortable": True, "fixed": False, "visible": True},
            {"prop": "claim_count", "label": "被领次数", "width": 100, "sortable": True, "fixed": False, "visible": True},
            {"prop": "enter_pool_date", "label": "进入公海日期", "width": 140, "sortable": True, "fixed": False, "visible": True},
            {"prop": "days_in_pool", "label": "在池天数", "width": 100, "sortable": False, "fixed": False, "visible": True},
            {"prop": "create_time", "label": "创建时间", "width": 165, "sortable": True, "fixed": False, "visible": True}
        ],
        "form_fields": []
    }
]
