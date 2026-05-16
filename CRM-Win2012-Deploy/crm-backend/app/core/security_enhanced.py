"""
CRM系统安全增强模块
提供SQL注入防护、XSS防护、CSRF防护、请求频率限制、IP黑名单等功能
"""
import time
import hashlib
import re
from functools import wraps
from typing import Optional, Callable, Set
from datetime import datetime, timedelta
from fastapi import Request, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
import json


class SecurityMiddleware(BaseHTTPMiddleware):
    """
    综合安全中间件
    
    功能：
    1. SQL注入检测和拦截
    2. XSS攻击防护
    3. CSRF Token验证
    4. 请求频率限制（防暴力破解）
    5. IP黑名单检查
    6. 敏感信息过滤
    7. Security Headers添加
    """
    
    # SQL注入特征模式
    SQL_INJECTION_PATTERNS = [
        r"(\%27)|(\')|(\-\-)|(\%23)|(#)",  # SQL注释
        r"((\%3D)|(=))[^\n]*((\%27)|(\'))",  # ' OR 1=1
        r"(\w*((\%27)|('))((\%6F)|o|(\%4F))r((\%27)|('))(\w+))",  # UNION SELECT
        r"((\%27)|('))union",  # UNION注入
        r"exec(\s|\+)+",  # 执行命令
        r"xp_cmdshell",  # SQL Server命令执行
        r"\;\s*drop\s+",  # DROP TABLE
        r"\;\s*delete\s+from",  # DELETE FROM
        r"'\s*or\s*'.*'\s*=\s*'",  # ' or ''='
        r"'\s*or\s*1\s*=\s*1",  # ' or 1=1
    ]
    
    # XSS攻击特征模式
    XSS_PATTERNS = [
        r"<script[^>]*>.*?</script>",  # <script>标签
        r"javascript:",  # javascript:协议
        r"on\w+\s*=",  # 事件处理器 onclick=等
        r"<iframe[^>]*>",  # iframe标签
        r"<object[^>]*>",  # object标签
        r"<embed[^>]*>",  # embed标签
        r"expression\s*\(",  # CSS表达式
        r"vbscript:",  # VBScript协议
    ]
    
    # 敏感信息正则（用于日志脱敏）
    SENSITIVE_DATA_PATTERNS = {
        'phone': r'1[3-9]\d{9}',
        'id_card': r'\d{17}[\dXx]',
        'bank_account': r'\d{16,19}',
        'credit_code': r'[0-9A-HJ-NPQRTUW-Y]{2}[0-9]{6}[0-9A-HJ-NPQRTUW-Y]{10}',
        'password': r'(?i)password["\s]*[:=]["\s]*\S+',
    }
    
    def __init__(self, app, 
                 rate_limit: int = 100,  # 每分钟请求数限制
                 max_request_size: int = 10 * 1024 * 1024,  # 最大请求体10MB
                 block_time: int = 300):  # 封锁时间（秒）
        super().__init__(app)
        self.rate_limit = rate_limit
        self.max_request_size = max_request_size
        self.block_time = block_time
        
        # 请求频率记录 {ip: [timestamp1, timestamp2, ...]}
        self.request_log: dict[str, list] = {}
        
        # IP黑名单
        self.blacklisted_ips: Set[str] = set()
        
        # CSRF Token存储（生产环境应使用Redis）
        self.csrf_tokens: dict[str, datetime] = {}
    
    async def dispatch(self, request: Request, call_next):
        """处理每个HTTP请求的安全检查"""
        
        client_ip = self._get_client_ip(request)
        path = request.url.path
        method = request.method
        
        # 1. IP黑名单检查
        if client_ip in self.blacklisted_ips:
            return JSONResponse(
                status_code=status.HTTP_403_FORBIDDEN,
                content={"code": 403, "message": "您的IP已被封禁"}
            )
        
        # 2. 频率限制检查
        if not await self._check_rate_limit(client_ip):
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "code": 429,
                    "message": "请求过于频繁，请稍后再试",
                    "retry_after": 60
                },
                headers={"Retry-After": "60"}
            )
        
        # 3. 请求大小检查
        content_length = request.headers.get('content-length')
        if content_length and int(content_length) > self.max_request_size:
            return JSONResponse(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                content={"code": 413, "message": "请求体过大"}
            )
        
        # 4. 对于POST/PUT/PATCH请求进行内容安全检查
        if method in ['POST', 'PUT', 'PATCH']:
            # 4.1 SQL注入检测
            body = await self._get_request_body(request)
            if body and self._detect_sql_injection(body):
                self._log_security_event('SQL_INJECTION', client_ip, path)
                return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={"code": 400, "message": "检测到非法输入"}
                )
            
            # 4.2 XSS攻击检测
            if body and self._detect_xss(body):
                self._log_security_event('XSS_ATTACK', client_ip, path)
                return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={"code": 400, "message": "检测到危险内容"}
                )
            
            # 4.3 CSRF Token验证（对于状态改变请求）
            if path.startswith('/api/') and not path.startswith('/api/auth/'):
                csrf_token = request.headers.get('X-CSRF-Token')
                if csrf_token and not self._validate_csrf_token(csrf_token):
                    return JSONResponse(
                        status_code=status.HTTP_403_FORBIDDEN,
                        content={"code": 403, "message": "CSRF验证失败"}
                    )
        
        # 5. 处理请求并添加安全响应头
        response = await call_next(request)
        
        # 添加安全响应头
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        response.headers['Content-Security-Policy'] = "default-src 'self'"
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        response.headers['Permissions-Policy'] = 'camera=(), microphone=(), geolocation=()'
        
        # 设置CSRF Token（如果需要）
        if method == 'GET' and path.startswith('/api/'):
            new_csrf_token = self._generate_csrf_token()
            response.headers['X-CSRF-Token'] = new_csrf_token
        
        return response
    
    def _get_client_ip(self, request: Request) -> str:
        """获取客户端真实IP"""
        forwarded = request.headers.get('X-Forwarded-For')
        if forwarded:
            return forwarded.split(',')[0].strip()
        real_ip = request.headers.get('X-Real-IP')
        if real_ip:
            return real_ip.strip()
        return request.client.host if request.client else 'unknown'
    
    async def _check_rate_limit(self, ip: str) -> bool:
        """检查请求频率"""
        now = time.time()
        
        if ip not in self.request_log:
            self.request_log[ip] = []
        
        # 清理60秒前的记录
        self.request_log[ip] = [
            t for t in self.request_log[ip] 
            if now - t < 60
        ]
        
        # 检查是否超过限制
        if len(self.request_log[ip]) >= self.rate_limit:
            return False
        
        # 记录本次请求
        self.request_log[ip].append(now)
        return True
    
    async def _get_request_body(self, request: Request) -> Optional[str]:
        """获取请求体"""
        try:
            body = await request.body()
            return body.decode('utf-8', errors='ignore')
        except Exception:
            return None
    
    def _detect_sql_injection(self, data: str) -> bool:
        """检测SQL注入"""
        data_lower = data.lower()
        for pattern in self.SQL_INJECTION_PATTERNS:
            if re.search(pattern, data_lower, re.IGNORECASE):
                return True
        return False
    
    def _detect_xss(self, data: str) -> bool:
        """检测XSS攻击"""
        for pattern in self.XSS_PATTERNS:
            if re.search(pattern, data, re.IGNORECASE | re.DOTALL):
                return True
        return False
    
    def _generate_csrf_token(self) -> str:
        """生成CSRF Token"""
        token = hashlib.sha256(f"{time.time()}{id(self)}".encode()).hexdigest()
        self.csrf_tokens[token] = datetime.now() + timedelta(hours=1)
        return token
    
    def _validate_csrf_token(self, token: str) -> bool:
        """验证CSRF Token"""
        if token not in self.csrf_tokens:
            return False
        if datetime.now() > self.csrf_tokens[token]:
            del self.csrf_tokens[token]
            return False
        return True
    
    def _log_security_event(self, event_type: str, ip: str, path: str):
        """记录安全事件"""
        import logging
        logger = logging.getLogger(__name__)
        logger.warning(
            f"🚨 安全事件 | 类型: {event_type} | "
            f"IP: {ip} | 路径: {path} | 时间: {datetime.now()}"
        )
        
        # 如果是严重攻击，自动加入黑名单
        if event_type in ['SQL_INJECTION', 'XSS_ATTACK']:
            self.blacklisted_ips.add(ip)
            logger.critical(f"🔒 已将IP {ip} 加入黑名单")
    
    @staticmethod
    def sanitize_input(data: str) -> str:
        """
        输入数据清洗
        
        - 转义HTML特殊字符
        - 移除危险字符
        - 限制长度
        """
        if not data:
            return data
        
        # HTML实体编码
        data = data.replace('&', '&amp;')
        data = data.replace('<', '&lt;')
        data = data.replace('>', '&gt;')
        data = data.replace('"', '&quot;')
        data = data.replace("'", '&#39;')
        
        # 移除控制字符（保留换行和制表符）
        data = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', data)
        
        # 限制长度（防止DoS）
        if len(data) > 10000:
            data = data[:10000]
        
        return data
    
    @staticmethod
    def mask_sensitive_data(text: str, mask_char: str = '*') -> str:
        """
        脱敏敏感信息
        
        手机号: 138****1234
        身份证: 110***********1234
        银行卡: **** **** **** 1234
        """
        if not text:
            return text
        
        # 手机号脱敏
        if re.match(r'^1[3-9]\d{9}$', text):
            return text[:3] + '****' + text[7:]
        
        # 身份证脱敏
        if re.match(r'^\d{17}[\dXx]$', text):
            return text[:3] + '*' * 11 + text[14:]
        
        # 银行卡号脱敏
        if re.match(r'^\d{16,19}$', text):
            return '**** **** **** ' + text[-4:]
        
        # 统一社会信用代码脱敏
        if re.match(r'^[0-9A-HJ-NPQRTUW-Y]{2}[0-9]{6}[0-9A-HJ-NPQRTUW-Y]{10}$', text):
            return text[:2] + '*' * 14 + text[-2:]
        
        return text


class InputValidator:
    """输入数据验证器"""
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """验证邮箱格式"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def validate_phone(phone: str) -> bool:
        """验证手机号格式"""
        pattern = r'^1[3-9]\d{9}$'
        return bool(re.match(pattern, phone))
    
    @staticmethod
    def validate_id_card(id_card: str) -> bool:
        """验证身份证号格式（简单校验）"""
        if not re.match(r'^\d{17}[\dXx]$', id_card):
            return False
        
        # 校验码验证
        weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
        checksum = 0
        for i in range(17):
            checksum += int(id_card[i]) * weights[i]
        
        mod = checksum % 11
        check_codes = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
        
        return id_card[17].upper() == check_codes[mod]
    
    @staticmethod
    def validate_credit_code(code: str) -> bool:
        """验证统一社会信用代码"""
        pattern = r'^[0-9A-HJ-NPQRTUW-Y]{2}[0-9]{6}[0-9A-HJ-NPQRTUW-Y]{10}$'
        return bool(re.match(pattern, code))
    
    @staticmethod
    def validate_url(url: str) -> bool:
        """验证URL安全性（防止javascript:等危险协议）"""
        dangerous_protocols = ['javascript:', 'vbscript:', 'data:']
        url_lower = url.lower().strip()
        
        for protocol in dangerous_protocols:
            if url_lower.startswith(protocol):
                return False
        
        # 基本URL格式检查
        if url_lower.startswith(('http://', 'https://')):
            return True
        
        return False
    
    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """
        文件名清洗（防止路径遍历攻击）
        
        移除: ../ ..\ / \
        保留: 字母、数字、中文、下划线、连字符、点
        """
        # 移除路径遍历字符
        filename = re.sub(r'[\\/\.\.]', '_', filename)
        
        # 只允许安全字符
        filename = re.sub(r'[^\w\u4e00-\u9fff\-_.]', '', filename)
        
        # 限制长度
        if len(filename) > 200:
            name, ext = os.path.splitext(filename)
            filename = name[:200-len(ext)] + ext
        
        # 确保不为空
        if not filename or filename.startswith('.'):
            filename = f"file_{int(time.time())}{ext}"
        
        return filename


def require_permissions(*required_roles: str):
    """
    权限装饰器
    
    使用示例:
        @router.get("/admin/data")
        @require_permissions("admin")
        async def get_admin_data():
            pass
    """
    from fastapi import Depends
    from functools import wraps
    
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, current_user: dict = Depends(get_current_user), **kwargs):
            if current_user["role"] not in required_roles:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"权限不足，需要角色: {'/'.join(required_roles)}"
                )
            return await func(*args, current_user=current_user, **kwargs)
        return wrapper
    return decorator


# 导出所有组件
__all__ = [
    'SecurityMiddleware',
    'InputValidator',
    'require_permissions',
]
