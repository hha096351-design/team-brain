"""
Web 路由

提供 Web 界面的 HTTP 路由
"""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path
from loguru import logger
from app.auth import get_current_user

router = APIRouter()
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")


async def check_auth(request: Request):
    user = await get_current_user(request)
    if not user:
        return None
    return user


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    user = await check_auth(request)
    if user:
        return RedirectResponse(url="/", status_code=302)
    return templates.TemplateResponse("login.html", {"request": request})


@router.get("/", response_class=HTMLResponse)
async def index(request: Request):
    user = await check_auth(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    return templates.TemplateResponse("chat.html", {
        "request": request,
        "user": user,
    })


@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    user = await check_auth(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "user": user,
    })


@router.get("/knowledge", response_class=HTMLResponse)
async def knowledge_page(request: Request):
    user = await check_auth(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    return templates.TemplateResponse("knowledge.html", {
        "request": request,
        "user": user,
    })


@router.get("/submissions", response_class=HTMLResponse)
async def submissions_page(request: Request):
    user = await check_auth(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    return templates.TemplateResponse("submissions.html", {
        "request": request,
        "user": user,
    })


@router.get("/settings", response_class=HTMLResponse)
async def settings(request: Request):
    user = await check_auth(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    return templates.TemplateResponse("settings.html", {
        "request": request,
        "user": user,
    })


@router.get("/admin/users", response_class=HTMLResponse)
async def admin_users(request: Request):
    user = await check_auth(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    if user.role != "admin":
        return RedirectResponse(url="/", status_code=302)
    return templates.TemplateResponse("admin_users.html", {
        "request": request,
        "user": user,
    })
