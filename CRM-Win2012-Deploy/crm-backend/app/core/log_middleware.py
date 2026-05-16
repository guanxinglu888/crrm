import time
import json
import logging
import traceback
from starlette.types import ASGIApp, Receive, Scope, Send
from starlette.requests import Request
from starlette.responses import JSONResponse
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models import OperationLog

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class OperationLogMiddleware:
    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive)
        path = request.url.path
        skip_paths = ['/docs', '/redoc', '/openapi.json', '/favicon.ico', '/health', '/']
        if path in skip_paths:
            await self.app(scope, receive, send)
            return

        start_time = time.time()
        method = request.method
        ip = request.client.host if request.client else 'unknown'

        request_data = ''

        status_code = 200
        error_message = None
        error_trace = None

        async def send_wrapper(message):
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = message.get("status", 200)
            await send(message)

        try:
            await self.app(scope, receive, send_wrapper)
        except Exception as e:
            status_code = 500
            error_message = f"{type(e).__name__}: {str(e)}"
            error_trace = traceback.format_exc()
            logger.error(f"API请求异常 [{method} {path}]: {error_message}")
            logger.error(error_trace)
            response = JSONResponse(
                status_code=500,
                content={"code": 500, "message": error_message, "data": None}
            )
            await response(scope, receive, send)

        execution_time = int((time.time() - start_time) * 1000)

        try:
            db: Session = SessionLocal()

            user_id = None
            username = None
            auth_header = request.headers.get('authorization', '')
            if auth_header.startswith('Bearer '):
                try:
                    token = auth_header.replace('Bearer ', '')
                    from app.core.security import decode_access_token
                    payload = decode_access_token(token)
                    if payload:
                        user_id = payload.get('sub')
                        username = payload.get('username')
                except Exception:
                    user_id = None
                    username = None

            operation = self._get_operation_name(method, path)

            if error_message:
                response_data = f'错误: {error_message}'
            else:
                response_data = f'status: {status_code}'

            log = OperationLog(
                user_id=user_id,
                username=username,
                operation=operation,
                method=method,
                path=path,
                ip=ip,
                request_data=request_data,
                response_data=response_data,
                status=0 if status_code >= 400 else 1,
                execution_time=execution_time,
                error_message=error_message,
                error_trace=error_trace,
                remark=''
            )

            db.add(log)
            db.commit()
        except Exception as e:
            logger.error(f'记录操作日志失败: {str(e)}')
        finally:
            if 'db' in locals():
                db.close()

    def _get_operation_name(self, method: str, path: str) -> str:
        path_parts = path.strip('/').split('/')

        if len(path_parts) >= 2 and path_parts[0] == 'api':
            module = path_parts[1] if len(path_parts) > 1 else 'unknown'

            operations = {
                'GET': '查询',
                'POST': '创建',
                'PUT': '更新',
                'DELETE': '删除',
                'PATCH': '修改'
            }

            action = operations.get(method, '未知')
            return f'{module}_{action}'

        operations = {
            'GET': '查询',
            'POST': '创建',
            'PUT': '更新',
            'DELETE': '删除',
            'PATCH': '修改'
        }
        action = operations.get(method, '访问')
        module = path_parts[0] if path_parts[0] else 'root'
        return f'{module}_{action}'
