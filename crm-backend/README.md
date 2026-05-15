# CRM Backend - FastAPI

## 依赖安装
```bash
pip install -r requirements.txt
```

## 启动开发服务器
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 启动生产服务器
```bash
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```
