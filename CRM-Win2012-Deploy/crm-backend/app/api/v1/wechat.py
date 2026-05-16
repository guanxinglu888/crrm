from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
import httpx
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.core.config import settings

router = APIRouter(prefix="/api/wechat", tags=["企业微信集成"])

WECHAT_CORP_ID = getattr(settings, 'WECHAT_CORP_ID', 'YOUR_CORP_ID')
WECHAT_CORP_SECRET = getattr(settings, 'WECHAT_CORP_SECRET', 'YOUR_CORP_SECRET')
WECHAT_AGENT_ID = getattr(settings, 'WECHAT_AGENT_ID', 'YOUR_AGENT_ID')

access_token_cache = {"token": None, "expires_at": 0}


async def get_wechat_access_token():
    """获取企业微信access_token"""
    import time
    current_time = time.time()
    
    if access_token_cache["token"] and current_time < access_token_cache["expires_at"]:
        return access_token_cache["token"]
    
    url = f"https://qyapi.weixin.qq.com/cgi-bin/gettoken?corpid={WECHAT_CORP_ID}&corpsecret={WECHAT_CORP_SECRET}"
    
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        data = response.json()
        
        if data.get("errcode") == 0:
            access_token_cache["token"] = data["access_token"]
            access_token_cache["expires_at"] = current_time + data["expires_in"] - 300
            return data["access_token"]
        else:
            raise HTTPException(status_code=500, detail=f"获取access_token失败: {data.get('errmsg')}")


@router.get("/oauth/authorize")
def get_oauth_authorize_url(
    redirect_uri: str,
    state: str = "STATE"
):
    """生成企业微信OAuth授权链接"""
    authorize_url = (
        f"https://open.weixin.qq.com/connect/oauth2/authorize?"
        f"appid={WECHAT_CORP_ID}"
        f"&redirect_uri={redirect_uri}"
        f"&response_type=code"
        f"&scope=snsapi_base"
        f"&state={state}#wechat_redirect"
    )
    return {"code": 200, "message": "success", "data": {"authorize_url": authorize_url}}


@router.get("/oauth/callback", response_model=dict)
async def oauth_callback(
    code: str = Query(...),
    db: Session = Depends(get_db)
):
    """企业微信OAuth回调，通过code获取用户信息"""
    access_token = await get_wechat_access_token()
    
    url = f"https://qyapi.weixin.qq.com/cgi-bin/user/getuserinfo?access_token={access_token}&code={code}"
    
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        data = response.json()
        
        if data.get("errcode") == 0:
            user_id = data.get("UserId") or data.get("userid")
            
            return {
                "code": 200,
                "message": "success",
                "data": {
                    "wechat_user_id": user_id,
                    "device_id": data.get("DeviceId"),
                }
            }
        else:
            raise HTTPException(status_code=400, detail=f"获取用户信息失败: {data.get('errmsg')}")


@router.post("/message/send", response_model=dict)
async def send_wechat_message(
    message_data: dict,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """发送企业微信应用消息"""
    access_token = await get_wechat_access_token()
    
    touser = message_data.get("touser", "@all")
    content = message_data.get("content", "您有一条新的通知")
    msgtype = message_data.get("msgtype", "text")
    
    url = f"https://qyapi.weixin.qq.com/cgi-bin/message/send?access_token={access_token}"
    
    payload = {
        "touser": touser,
        "msgtype": msgtype,
        "agentid": int(WECHAT_AGENT_ID),
    }
    
    if msgtype == "text":
        payload["text"] = {"content": content}
    elif msgtype == "textcard":
        payload["textcard"] = {
            "title": message_data.get("title", "通知"),
            "description": content,
            "url": message_data.get("url", ""),
            "btntxt": "详情"
        }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=payload)
        data = response.json()
        
        if data.get("errcode") == 0:
            from app.models import NotificationLog
            log = NotificationLog(
                type="wechat",
                target=touser,
                content=content,
                status=1,
                user_id=current_user["id"]
            )
            db.add(log)
            db.commit()
            
            return {"code": 200, "message": "消息发送成功", "data": data}
        else:
            return {"code": 500, "message": f"消息发送失败: {data.get('errmsg')}"}


@router.get("/user/info", response_model=dict)
async def get_wechat_user_info(
    wechat_user_id: str,
    current_user: dict = Depends(get_current_user)
):
    """获取企业微信成员详情"""
    access_token = await get_wechat_access_token()
    
    url = f"https://qyapi.weixin.qq.com/cgi-bin/user/get?access_token={access_token}&userid={wechat_user_id}"
    
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        data = response.json()
        
        if data.get("errcode") == 0:
            return {"code": 200, "message": "success", "data": data}
        else:
            raise HTTPException(status_code=400, detail=f"获取用户信息失败: {data.get('errmsg')}")


@router.get("/department/list", response_model=dict)
async def get_department_list(
    current_user: dict = Depends(get_current_user)
):
    """获取部门列表"""
    access_token = await get_wechat_access_token()
    
    url = f"https://qyapi.weixin.qq.com/cgi-bin/department/list?access_token={access_token}"
    
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        data = response.json()
        
        if data.get("errcode") == 0:
            return {"code": 200, "message": "success", "data": data.get("department", [])}
        else:
            raise HTTPException(status_code=400, detail=f"获取部门列表失败: {data.get('errmsg')}")
