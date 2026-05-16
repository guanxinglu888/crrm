from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
import logging
import pandas as pd
from io import BytesIO

from app.core.database import get_db
from app.core.security import get_current_user
from app.models import Customer, SeaCustomer

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/excel", tags=["Excel导入导出"])

# 文件上传安全配置 (修复M-003: 添加文件大小限制)
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB 最大文件限制
ALLOWED_EXTENSIONS = {'.xlsx', '.xls'}  # 允许的文件扩展名


def _clean_val(val):
    if val is None or pd.isna(val):
        return None
    s = str(val).strip()
    if s in ('', 'nan', '-', 'None'):
        return None
    return s


def _parse_date(val):
    if val is None:
        return None
    try:
        s = str(val).strip()
        if s in ('', 'nan', '-', 'None'):
            return None
        return datetime.strptime(s, '%Y-%m-%d').date()
    except (ValueError, TypeError):
        return None


def _parse_int(val):
    if val is None:
        return None
    try:
        s = str(val).strip().replace('人', '')
        if s in ('', 'nan', '-', 'None'):
            return None
        return int(float(s))
    except (ValueError, TypeError):
        return None


async def validate_uploaded_file(file: UploadFile) -> bytes:
    """
    验证上传的文件（安全加固）
    
    Args:
        file: 上传的文件对象
        
    Returns:
        文件内容(bytes)
        
    Raises:
        HTTPException: 文件验证失败
    """
    # 1. 验证文件扩展名
    file_ext = '.' + file.filename.split('.')[-1].lower() if '.' in file.filename else ''
    if file_ext not in ALLOWED_EXTENSIONS:
        logger.warning(f"不支持的文件类型: {file.filename}")
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件类型，仅允许: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    # 2. 读取文件内容
    content = await file.read()
    
    # 3. 验证文件大小
    if len(content) > MAX_FILE_SIZE:
        logger.warning(f"文件过大: {file.filename} ({len(content)} bytes > {MAX_FILE_SIZE} bytes)")
        raise HTTPException(
            status_code=400,
            detail=f"文件过大，最大允许{MAX_FILE_SIZE // (1024*1022)}MB"
        )
    
    # 4. 验证文件非空
    if not content or len(content) == 0:
        raise HTTPException(status_code=400, detail="文件内容为空")
    
    logger.info(f"文件验证通过: {file.filename} ({len(content)} bytes)")
    return content


@router.post("/import/sea-customers", response_model=dict)
async def import_sea_customers_from_excel(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """从Excel导入公海客户(支持爱企查模板，表头在第三行)"""
    try:
        # 使用安全的文件验证（修复M-003）
        content = await validate_uploaded_file(file)

        try:
            df = pd.read_excel(BytesIO(content), header=2)
        except Exception as e:
            try:
                df = pd.read_excel(BytesIO(content))
            except Exception as e2:
                raise HTTPException(status_code=400, detail=f"Excel解析失败: {str(e2)}")

        if df.empty:
            raise HTTPException(status_code=400, detail="Excel文件为空")

        success_count = 0
        fail_count = 0
        errors = []

        for idx, row in df.iterrows():
            try:
                company_name = _clean_val(row.get('企业名称'))
                if not company_name:
                    fail_count += 1
                    errors.append({"row": idx + 4, "error": "企业名称为空"})
                    continue

                credit_code = _clean_val(row.get('统一社会信用代码'))
                if credit_code:
                    existing = db.query(SeaCustomer).filter(SeaCustomer.credit_code == credit_code).first()
                    if existing:
                        fail_count += 1
                        errors.append({"row": idx + 4, "error": f"统一社会信用代码已存在: {credit_code}"})
                        continue

                sea_customer = SeaCustomer(
                    company_name=company_name,
                    business_status=_clean_val(row.get('经营状态')),
                    legal_person=_clean_val(row.get('法定代表人')),
                    registered_capital=_clean_val(row.get('注册资本')),
                    paid_capital=_clean_val(row.get('实缴资本')),
                    establish_date=_parse_date(row.get('成立日期')),
                    approval_date=_parse_date(row.get('核准日期')),
                    business_period=_clean_val(row.get('营业期限')),
                    province=_clean_val(row.get('所属省份')),
                    city=_clean_val(row.get('所属城市')),
                    district=_clean_val(row.get('所属区县')),
                    phone=_clean_val(row.get('电话')),
                    additional_phones=_clean_val(row.get('更多电话')),
                    email=_clean_val(row.get('邮箱')),
                    additional_emails=_clean_val(row.get('更多邮箱')),
                    credit_code=credit_code,
                    tax_id=_clean_val(row.get('纳税人识别号')),
                    business_reg_no=_clean_val(row.get('工商注册号')),
                    org_code=_clean_val(row.get('组织机构代码')),
                    insured_count=_clean_val(row.get('参保人数')),
                    company_type=_clean_val(row.get('企业类型')),
                    industry=_clean_val(row.get('所属行业')),
                    former_name=_clean_val(row.get('曾用名')),
                    address=_clean_val(row.get('注册地址')),
                    annual_report_address=_clean_val(row.get('最新年报地址')),
                    website=_clean_val(row.get('网址')),
                    business_scope=_clean_val(row.get('经营范围')),
                    store_name=_clean_val(row.get('门店名称')),
                    is_chain=1 if str(row.get('是否连锁', '')).strip() in ['是', '1', 'True'] else 0,
                    enter_reason=_clean_val(row.get('进入公海原因')) or 'Excel导入',
                )
                db.add(sea_customer)
                success_count += 1
            except Exception as e:
                fail_count += 1
                # 安全加固：不暴露内部错误详情 (修复L-002)
                logger.error(f"导入第{idx + 4}行数据失败: {str(e)}", exc_info=True)
                errors.append({"row": idx + 4, "error": "数据处理错误，请检查数据格式"})

        db.commit()

        return {
            "code": 200,
            "message": f"导入完成: 成功{success_count}条, 失败{fail_count}条",
            "data": {
                "success_count": success_count,
                "fail_count": fail_count,
                "errors": errors[:10]
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        # 安全加固：记录详细日志，返回通用错误信息 (修复L-002)
        logger.error(f"公海客户导入异常: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="导入过程中发生内部错误，请联系管理员")


@router.post("/import/customers", response_model=dict)
async def import_customers_from_excel(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """从Excel导入客户(支持爱企查模板)"""
    try:
        content = await validate_uploaded_file(file)

        try:
            df = pd.read_excel(BytesIO(content))
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Excel解析失败: {str(e)}")

        if df.empty:
            raise HTTPException(status_code=400, detail="Excel文件为空")

        success_count = 0
        fail_count = 0
        errors = []

        for idx, row in df.iterrows():
            try:
                company_name = _clean_val(row.get('企业名称'))
                if not company_name:
                    fail_count += 1
                    errors.append({"row": idx + 1, "error": "企业名称为空"})
                    continue

                credit_code = _clean_val(row.get('统一社会信用代码'))
                if credit_code:
                    existing = db.query(Customer).filter(Customer.credit_code == credit_code).first()
                    if existing:
                        fail_count += 1
                        errors.append({"row": idx + 1, "error": f"统一社会信用代码已存在: {credit_code}"})
                        continue

                customer = Customer(
                    company_name=company_name,
                    business_status=_clean_val(row.get('经营状态')),
                    legal_person=_clean_val(row.get('法定代表人')),
                    registered_capital=_clean_val(row.get('注册资本')),
                    paid_capital=_clean_val(row.get('实缴资本')),
                    establish_date=_parse_date(row.get('成立日期')),
                    approval_date=_parse_date(row.get('核准日期')),
                    business_period=_clean_val(row.get('营业期限')),
                    province=_clean_val(row.get('所属省份')),
                    city=_clean_val(row.get('所属城市')),
                    district=_clean_val(row.get('所属区县')),
                    phone=_clean_val(row.get('电话')),
                    additional_phones=_clean_val(row.get('更多电话')),
                    email=_clean_val(row.get('邮箱')),
                    additional_emails=_clean_val(row.get('更多邮箱')),
                    credit_code=credit_code,
                    tax_id=_clean_val(row.get('纳税人识别号')),
                    business_reg_no=_clean_val(row.get('工商注册号')),
                    org_code=_clean_val(row.get('组织机构代码')),
                    insured_count=_clean_val(row.get('参保人数')),
                    company_type=_clean_val(row.get('企业类型')),
                    industry=_clean_val(row.get('所属行业')),
                    former_name=_clean_val(row.get('曾用名')),
                    address=_clean_val(row.get('注册地址')),
                    annual_report_address=_clean_val(row.get('最新年报地址')),
                    website=_clean_val(row.get('网址')),
                    business_scope=_clean_val(row.get('经营范围')),
                    store_name=_clean_val(row.get('门店名称')),
                    is_chain=1 if str(row.get('是否连锁', '')).strip() in ['是', '1', 'True'] else 0,
                    status=1,
                    create_by=current_user["id"]
                )
                db.add(customer)
                success_count += 1
            except Exception as e:
                fail_count += 1
                # 安全加固：不暴露内部错误详情 (修复L-002)
                logger.error(f"导入第{idx + 1}行数据失败: {str(e)}", exc_info=True)
                errors.append({"row": idx + 1, "error": "数据处理错误，请检查数据格式"})

        db.commit()

        return {
            "code": 200,
            "message": f"导入完成: 成功{success_count}条, 失败{fail_count}条",
            "data": {
                "success_count": success_count,
                "fail_count": fail_count,
                "errors": errors[:10]
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        # 安全加固：记录详细日志，返回通用错误信息 (修复L-002)
        logger.error(f"客户导入异常: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="导入过程中发生内部错误，请联系管理员")


@router.get("/export/customers", response_model=dict)
def export_customers(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """导出客户Excel"""
    query = db.query(Customer)
    if current_user["role"] == "sales":
        query = query.filter(Customer.owner_id == current_user["id"])

    customers = query.all()
    data = []
    for c in customers:
        data.append({
            "企业名称": c.company_name,
            "法定代表人": c.legal_person,
            "电话": c.phone,
            "统一社会信用代码": c.credit_code,
            "所属行业": c.industry,
            "所属省份": c.province,
            "所属城市": c.city,
            "地址": c.address,
            "门店名称": c.store_name,
            "是否连锁": "是" if c.is_chain == 1 else "否",
            "联系人": c.contact_person,
            "等级": c.level,
            "来源": c.source,
            "创建时间": str(c.create_time) if c.create_time else ""
        })

    return {"code": 200, "message": "success", "data": data}


@router.get("/template/sea-customers", response_model=dict)
def download_sea_customers_template():
    """下载公海客户导入模板"""
    return {
        "code": 200,
        "message": "success",
        "data": {
            "columns": ["企业名称", "法定代表人", "电话", "统一社会信用代码", "所属行业", "所属省份", "所属城市", "注册地址", "门店名称", "是否连锁", "进入公海原因"],
            "filename": "公海客户导入模板"
        }
    }


@router.get("/template/customers", response_model=dict)
def download_customers_template():
    """下载客户导入模板"""
    return {
        "code": 200,
        "message": "success",
        "data": {
            "columns": ["企业名称", "经营状态", "法定代表人", "注册资本", "成立日期", "电话", "邮箱", "统一社会信用代码", "所属行业", "所属省份", "所属城市", "注册地址", "门店名称", "是否连锁", "联系人", "等级", "来源"],
            "filename": "客户信息导入模板"
        }
    }


@router.get("/template/{type}", response_model=dict)
def download_template(type: str):
    """下载导入模板"""
    templates = {
        "sea": {
            "columns": ["企业名称", "法定代表人", "电话", "统一社会信用代码", "所属行业", "所属省份", "所属城市", "注册地址", "门店名称", "是否连锁", "进入公海原因"],
            "filename": "公海客户导入模板"
        },
        "customer": {
            "columns": ["企业名称", "经营状态", "法定代表人", "注册资本", "成立日期", "电话", "邮箱", "统一社会信用代码", "所属行业", "所属省份", "所属城市", "注册地址", "门店名称", "是否连锁", "联系人", "等级", "来源"],
            "filename": "客户信息导入模板"
        }
    }

    if type not in templates:
        raise HTTPException(status_code=404, detail="模板类型不存在")

    return {"code": 200, "message": "success", "data": templates[type]}
