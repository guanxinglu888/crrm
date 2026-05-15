"""
合同打印模板API
支持多种打印模板，从数据库读取配置
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database import get_db
from app.core.security import get_current_user
from app.api.v1.system_config import get_company_config, get_print_config

router = APIRouter(prefix="/api/print", tags=["打印服务"])


def _get_company_info(db: Session) -> dict:
    """从数据库获取公司信息"""
    return {
        "company_name": get_company_config(db, "company_name", "公司名称"),
        "company_address": get_company_config(db, "company_address", "公司地址"),
        "company_phone": get_company_config(db, "company_phone", "电话"),
        "company_fax": get_company_config(db, "company_fax", "传真"),
        "company_email": get_company_config(db, "company_email", "邮箱"),
        "company_website": get_company_config(db, "company_website", "网站"),
        "company_bank": get_company_config(db, "company_bank", "开户银行"),
        "company_bank_account": get_company_config(db, "company_bank_account", "银行账号"),
        "company_tax_no": get_company_config(db, "company_tax_no", "税号"),
        "company_logo_url": get_company_config(db, "company_logo_url", ""),
    }


@router.get("/contract/{contract_id}", summary="合同打印预览")
async def print_contract(
    contract_id: int,
    template: str = Query("standard", description="模板类型: standard/classic/modern"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取合同打印数据"""
    from app.models import Contract, Customer, User

    contract = db.query(Contract).filter(Contract.id == contract_id).first()
    if not contract:
        return {"code": 404, "message": "合同不存在", "data": None}

    if current_user["role"] == "sales" and contract.owner_id != current_user["id"]:
        return {"code": 403, "message": "无权访问", "data": None}

    customer = db.query(Customer).filter(Customer.id == contract.customer_id).first() if contract.customer_id else None
    owner = db.query(User).filter(User.id == contract.owner_id).first() if contract.owner_id else None

    company_info = _get_company_info(db)
    contract_intro = get_company_config(db, "contract_intro", "甲乙双方本着平等自愿、诚实信用的原则，经友好协商，就以下事宜达成一致，特签订本合同。")
    show_bank = get_print_config(db, "print_show_bank", "true") == "true"

    contract_data = {
        "contract_no": contract.contract_no or "",
        "contract_name": contract.contract_name or "",
        "customer_name": customer.company_name if customer else "",
        "customer_address": customer.address if customer else "",
        "customer_phone": customer.phone if customer else "",
        "customer_contact": contract.contact_person or "",
        "total_amount": float(contract.total_amount or 0),
        "total_amount_cn": _number_to_cn(float(contract.total_amount or 0)),
        "sign_date": contract.create_time.strftime("%Y年%m月%d日") if contract.create_time else "",
        "start_date": contract.start_date.strftime("%Y年%m月%d日") if contract.start_date else "",
        "end_date": contract.end_date.strftime("%Y年%m月%d日") if contract.end_date else "",
        "payment_method": _get_payment_method_text(contract.payment_method) if contract.payment_method else "银行转账",
        "owner_name": owner.real_name if owner else "",
        "owner_phone": owner.phone if owner else "",
        "remark": contract.remark or "",
        "intro": contract_intro,
        "show_bank": show_bank,
        **company_info
    }

    return {
        "code": 200,
        "message": "success",
        "data": contract_data,
        "template": template
    }


@router.get("/quotation/{quotation_id}", summary="报价单打印预览")
async def print_quotation(
    quotation_id: int,
    template: str = Query("standard", description="模板类型: standard/classic/modern"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取报价单打印数据"""
    from app.models import Quotation, QuotationItem, Customer, User

    quotation = db.query(Quotation).filter(Quotation.id == quotation_id).first()
    if not quotation:
        return {"code": 404, "message": "报价单不存在", "data": None}

    if current_user["role"] == "sales" and quotation.owner_id != current_user["id"]:
        return {"code": 403, "message": "无权访问", "data": None}

    customer = db.query(Customer).filter(Customer.id == quotation.customer_id).first() if quotation.customer_id else None
    owner = db.query(User).filter(User.id == quotation.owner_id).first() if quotation.owner_id else None
    items = db.query(QuotationItem).filter(QuotationItem.quotation_id == quotation_id).all()

    company_info = _get_company_info(db)
    quotation_intro = get_company_config(db, "quotation_intro", "感谢您对我公司的信任，现为您提供以下报价方案，请审阅。")
    show_bank = get_print_config(db, "print_show_bank", "true") == "true"

    quotation_data = {
        "quotation_no": quotation.quotation_no or "",
        "quotation_title": quotation.quotation_title or "",
        "customer_name": customer.company_name if customer else "",
        "customer_address": customer.address if customer else "",
        "customer_phone": customer.phone if customer else "",
        "customer_contact": quotation.contact_person or "",
        "subtotal": float(quotation.subtotal or 0),
        "discount_amount": float(quotation.discount_amount or 0),
        "total_amount": float(quotation.total_amount or 0),
        "final_amount": float(quotation.final_amount or 0),
        "final_amount_cn": _number_to_cn(float(quotation.final_amount or 0)),
        "validity_days": quotation.validity_days or 30,
        "create_date": quotation.create_time.strftime("%Y年%m月%d日") if quotation.create_time else "",
        "owner_name": owner.real_name if owner else "",
        "owner_phone": owner.phone if owner else "",
        "remark": quotation.remark or "",
        "intro": quotation_intro,
        "show_bank": show_bank,
        "items": [
            {
                "no": i + 1,
                "product_name": item.product_name or "",
                "specification": item.specification or "",
                "unit": item.unit or "项",
                "quantity": item.quantity or 1,
                "unit_price": float(item.unit_price or 0),
                "subtotal": float(item.subtotal or 0),
            }
            for i, item in enumerate(items)
        ],
        **company_info
    }

    return {
        "code": 200,
        "message": "success",
        "data": quotation_data,
        "template": template
    }


@router.get("/templates", summary="获取打印模板列表")
async def get_templates(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取可用的打印模板"""
    default_template = get_print_config(db, "print_default_template", "standard")

    templates = [
        {
            "id": "standard",
            "name": "标准模板",
            "description": "简洁大方，适合正式场合",
            "is_default": default_template == "standard"
        },
        {
            "id": "classic",
            "name": "经典模板",
            "description": "传统样式，庄重正式",
            "is_default": default_template == "classic"
        },
        {
            "id": "modern",
            "name": "现代模板",
            "description": "现代简约风格",
            "is_default": default_template == "modern"
        },
    ]
    return {"code": 200, "message": "success", "data": templates}


def _number_to_cn(number):
    """数字转中文大写"""
    if not number:
        return "零元整"

    units = ["仟", "佰", "拾", "亿", "仟", "佰", "拾", "万", "仟", "佰", "拾", "元"]
    digits = ["零", "壹", "贰", "叁", "肆", "伍", "陆", "柒", "捌", "玖"]

    number = int(number)
    if number == 0:
        return "零元整"

    negative = False
    if number < 0:
        negative = True
        number = -number

    result = ""
    str_num = str(number)

    for i, digit in enumerate(str_num):
        num = int(digit)
        unit_idx = len(str_num) - i - 1
        result += digits[num] + units[unit_idx + 4]

    result = result.replace("零仟", "零").replace("零佰", "零").replace("零拾", "零")
    while "零零" in result:
        result = result.replace("零零", "零")
    result = result.rstrip("零").replace("零元", "元")

    if negative:
        result = "负" + result

    return result + "整"


def _get_payment_method_text(method):
    """获取付款方式文本"""
    methods = {
        "一次性": "一次性支付",
        "分期": "分期支付",
        "预付": "预付50%，交付后付50%",
        "月结": "月结30天",
    }
    return methods.get(method, method or "银行转账")
