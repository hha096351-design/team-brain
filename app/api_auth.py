"""
认证相关 API 路由
"""

import json
from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import JSONResponse, RedirectResponse
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_session
from app.db.crud import get_user_by_username, create_user, get_all_users, update_user, get_user_by_id
from app.auth import verify_password, create_access_token, require_login, require_admin, hash_password

router = APIRouter(prefix="/api/auth", tags=["auth"])


class LoginRequest(BaseModel):
    username: str
    password: str


class RegisterRequest(BaseModel):
    username: str
    password: str
    display_name: str
    email: Optional[str] = None
    role: Optional[str] = "member"


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str


@router.post("/login")
async def login(req: LoginRequest):
    async for session in get_session():
        user = await get_user_by_username(session, req.username)
        if not user or not verify_password(req.password, user.password_hash):
            raise HTTPException(status_code=401, detail="用户名或密码错误")
        if not user.is_active:
            raise HTTPException(status_code=403, detail="账号已被禁用")

        token = create_access_token(user.id, user.username, user.role)
        response = JSONResponse({
            "success": True,
            "user": {
                "id": user.id,
                "username": user.username,
                "display_name": user.display_name,
                "role": user.role,
            }
        })
        response.set_cookie(
            key="access_token",
            value=token,
            httponly=True,
            max_age=86400,
            samesite="lax",
        )
        return response


@router.post("/logout")
async def logout():
    response = JSONResponse({"success": True})
    response.delete_cookie("access_token")
    return response


@router.get("/me")
async def get_me(request: Request):
    user = await require_login(request)
    return {
        "id": user.id,
        "username": user.username,
        "display_name": user.display_name,
        "email": user.email,
        "role": user.role,
        "is_active": user.is_active,
    }


@router.post("/change-password")
async def change_password(req: ChangePasswordRequest, request: Request):
    user = await require_login(request)
    if not verify_password(req.old_password, user.password_hash):
        raise HTTPException(status_code=400, detail="原密码错误")
    async for session in get_session():
        await update_user(session, user.id, password=req.new_password)
    return {"success": True, "message": "密码修改成功"}


@router.get("/users")
async def list_users(request: Request):
    admin = await require_admin(request)
    async for session in get_session():
        users = await get_all_users(session)
        return [{
            "id": u.id,
            "username": u.username,
            "display_name": u.display_name,
            "email": u.email,
            "role": u.role,
            "is_active": u.is_active,
            "created_at": u.created_at.isoformat() if u.created_at else None,
        } for u in users]


@router.post("/users")
async def create_new_user(req: RegisterRequest, request: Request):
    admin = await require_admin(request)
    async for session in get_session():
        existing = await get_user_by_username(session, req.username)
        if existing:
            raise HTTPException(status_code=400, detail="用户名已存在")
        user = await create_user(
            session,
            username=req.username,
            password=req.password,
            display_name=req.display_name,
            email=req.email,
            role=req.role,
        )
        return {
            "success": True,
            "user": {
                "id": user.id,
                "username": user.username,
                "display_name": user.display_name,
                "role": user.role,
            }
        }


@router.put("/users/{user_id}")
async def update_user_info(user_id: int, request: Request):
    admin = await require_admin(request)
    body = await request.json()
    async for session in get_session():
        user = await get_user_by_id(session, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="用户不存在")
        allowed_fields = ["display_name", "email", "role", "is_active"]
        update_data = {k: v for k, v in body.items() if k in allowed_fields}
        if "password" in body:
            update_data["password"] = body["password"]
        await update_user(session, user_id, **update_data)
        return {"success": True, "message": "用户信息已更新"}


@router.delete("/users/{user_id}")
async def delete_user(user_id: int, request: Request):
    admin = await require_admin(request)
    async for session in get_session():
        await update_user(session, user_id, is_active=False)
        return {"success": True, "message": "用户已禁用"}
