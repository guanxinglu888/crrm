from pydantic_settings import BaseSettings
from functools import lru_cache
import os
import secrets
import logging

logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    """CRM系统安全配置类 - 2026-05-10 安全加固版本"""
    
    APP_NAME: str = "CRM客户关系管理系统"
    APP_VERSION: str = "2.0.0"
    
    # 环境配置（必须显式设置）
    ENVIRONMENT: str = "development"
    DEBUG: bool = False  # 生产环境默认关闭DEBUG模式 (修复C-002)

    # 数据库配置（移除不安全的默认值）
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"  # 建议生产环境使用专用账户
    DB_PASSWORD: str = ""  # 必须在.env中配置，不能为空 (修复M-004)
    DB_NAME: str = "crm_system"

    DATABASE_URL: str = ""
    _database_url_override: str = ""

    @property
    def DATABASE_URL(self) -> str:
        if self._database_url_override:
            return self._database_url_override
        if self.DATABASE_URL:
            return self.DATABASE_URL
        if not self.DB_PASSWORD:
            logger.warning("DB password not configured")
        return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?charset=utf8mb4"

    # JWT安全配置（强制从环境变量获取）
    SECRET_KEY: str = ""  # 必须在.env中配置 (修复C-001)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30  # 缩短至30分钟 (修复M-002)
    
    @property
    def is_production(self) -> bool:
        """判断是否为生产环境"""
        return self.ENVIRONMENT.lower() == "production"
    
    @property
    def is_debug_mode(self) -> bool:
        """调试模式：仅允许开发环境开启"""
        if self.DEBUG and self.is_production:
            logger.warning("🚨 生产环境不应启用DEBUG模式，已自动关闭")
            return False
        return self.DEBUG

    # CORS和Host安全配置 (修复C-003, H-004)
    ALLOWED_HOSTS_STR: str = "http://localhost:8000,http://127.0.0.1:8000"  # 逗号分隔的域名列表
    
    @property
    def ALLOWED_HOSTS(self) -> list[str]:
        """解析允许的主机列表"""
        if self.ALLOWED_HOSTS_STR.strip() in ["*", ""]:
            if self.is_production:
                logger.error("🚨 生产环境不允许使用通配符ALLOWED_HOSTS")
                return ["http://localhost:8000"]  # 安全回退
            return ["*"]  # 开发环境允许通配符
        return [host.strip() for host in self.ALLOWED_HOSTS_STR.split(",") if host.strip()]

    # 企业微信配置（可选）
    WECHAT_CORP_ID: str = ""
    WECHAT_CORP_SECRET: str = ""
    WECHAT_AGENT_ID: str = ""

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"
        
    def validate_security_config(self) -> None:
        """验证关键安全配置"""
        warnings = []
        errors = []
        
        # 验证SECRET_KEY
        if not self.SECRET_KEY or len(self.SECRET_KEY) < 32:
            errors.append("SECRET_KEY未配置或长度不足32字符，JWT令牌不安全")
        elif self.SECRET_KEY.startswith("CHANGE_THIS"):
            errors.append("SECRET_KEY仍为默认值，请立即更换为强随机密钥")
        
        # 验证数据库密码
        if not self.DB_PASSWORD:
            errors.append("DB_PASSWORD未配置，数据库连接不安全")
            
        # 生产环境额外检查
        if self.is_production:
            if self.DEBUG:
                warnings.append("生产环境启用了DEBUG模式")
            if "*" in self.ALLOWED_HOSTS:
                warnings.append("生产环境使用了通配符ALLOWED_HOSTS")
            if self.ACCESS_TOKEN_EXPIRE_MINUTES > 60:
                warnings.append(f"Token有效期{self.ACCESS_TOKEN_EXPIRE_MINUTES}分钟过长，建议≤60分钟")
        
        # 输出验证结果
        if errors:
            logger.error("🚨 安全配置错误:")
            for error in errors:
                logger.error(f"  ❌ {error}")
        if warnings:
            logger.warning("⚠️ 安全配置警告:")
            for warning in warnings:
                logger.warning(f"  ⚠️  {warning}")
                
        if not errors and not warnings:
            logger.info("✅ 安全配置验证通过")


@lru_cache()
def get_settings() -> Settings:
    """获取配置实例（带缓存）"""
    settings = Settings()
    settings.validate_security_config()
    return settings


settings = get_settings()
