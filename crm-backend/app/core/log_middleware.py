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

# 使用我们的日志配置而不是重新配置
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
        # 读取请求体数据（需要缓存，因为请求体只能读取一次）
        if method in ['POST', 'PUT', 'PATCH']:
            try:
                body = await request.body()
                if body:
                    try:
                        request_data = json.loads(body.decode('utf-8'))
                        # 重新包装 receive，让下游能继续读取请求体
                        body_ = body
                        async def receive_():
                            return {
                                "type": "http.request",
                                "body": body_,
                                "more_body": False
                            }
                        receive = receive_
                    except:
                        request_data = body.decode('utf-8', errors='ignore')
            except Exception as e:
                logger.debug(f"读取请求体失败: {e}")

        status_code = 200
        error_message = None
        error_trace = None
        response_body = b''

        async def send_wrapper(message):
            nonlocal status_code, response_body
            if message["type"] == "http.response.start":
                status_code = message.get("status", 200)
            elif message["type"] == "http.response.body":
                response_body += message.get("body", b"")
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

            # 处理响应数据
            response_data = ''
            if response_body:
                try:
                    response_json = json.loads(response_body.decode('utf-8'))
                    response_data = json.dumps(response_json, ensure_ascii=False)
                except:
                    response_data = response_body.decode('utf-8', errors='ignore')
            elif error_message:
                response_data = f'错误: {error_message}'
            else:
                response_data = f'status: {status_code}'

            # 处理请求数据为字符串
            request_str = json.dumps(request_data, ensure_ascii=False) if isinstance(request_data, (dict, list)) else str(request_data)

            log = OperationLog(
                user_id=user_id,
                username=username,
                operation=operation,
                method=method,
                path=path,
                ip=ip,
                request_data=request_str[:1000] if request_str else '',  # 限制长度
                response_data=response_data[:2000] if response_data else '',  # 限制长度
                status=0 if status_code >= 400 else 1,
                execution_time=execution_time,
                error_message=error_message,
                error_trace=error_trace[:2000] if error_trace else '',
                remark=''
            )

            db.add(log)
            db.commit()
            logger.info(f"记录操作日志: {username} - {operation} - {status_code} - {execution_time}ms")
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
