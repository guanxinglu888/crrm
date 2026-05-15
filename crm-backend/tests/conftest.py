"""
CRM系统测试配置文件
"""
import pytest
from datetime import datetime, timedelta
import asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.core.database import get_db, Base
from app.models import *


@pytest.fixture(scope="session")
def event_loop():
    """创建事件循环"""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
async def db_session():
    """
    创建测试数据库会话
    每个测试函数执行前后都会创建和清理数据
    """
    # 使用SQLite内存数据库进行测试
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False
    )
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async_session = sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False
    )
    
    session = async_session()
    
    yield session
    
    await session.close()
    await engine.dispose()


@pytest.fixture(scope="function")
async def client(db_session):
    """
    创建测试客户端
    注入测试数据库会话
    """
    async def override_get_db():
        yield db_session
    
    app.dependency_overrides[get_db] = override_get_db
    
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    
    app.dependency_overrides.clear()


@pytest.fixture
def auth_headers():
    """
    创建认证头
    使用测试用户token
    """
    from datetime import timedelta
    from jose import jwt
    from app.core.config import settings
    
    token_data = {
        "sub": "1",
        "username": "test_user",
        "real_name": "测试用户",
        "role": "admin",
        "exp": datetime.utcnow() + timedelta(hours=1)
    }
    
    token = jwt.encode(token_data, settings.SECRET_KEY, algorithm="HS256")
    
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def sample_customer_data():
    """示例客户数据"""
    return {
        "company_name": "测试科技有限公司",
        "legal_person": "张三",
        "phone": "13800138000",
        "credit_code": "91110000MA00123456",
        "industry": "信息技术",
        "province": "北京",
        "city": "北京",
        "address": "北京市海淀区中关村大街1号",
        "contact_person": "李四",
        "level": "A"
    }


@pytest.fixture
def sample_lead_data():
    """示例线索数据"""
    return {
        "name": "测试线索公司",
        "contact": "王五",
        "phone": "13900139000",
        "source": "网络推广",
        "remark": "这是一个测试线索"
    }


@pytest.fixture
def sample_opportunity_data(sample_customer_data):
    """示例商机数据"""
    return {
        "name": "CRM系统采购项目",
        "customer_id": 1,
        "amount": 100000.00,
        "stage": "需求确认",
        "probability": 30,
        "close_date": "2026-12-31",
        "remark": "重要商机"
    }
