"""
知识库 API 路由
"""

import os
import json
import shutil
from pathlib import Path
from fastapi import APIRouter, Request, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse, FileResponse
from typing import Optional, List
from app.db.database import get_session
from app.db.crud import (
    create_knowledge_item, get_knowledge_item_by_id, get_knowledge_items,
    update_knowledge_item, delete_knowledge_item,
)
from app.auth import require_login

router = APIRouter(prefix="/api/knowledge", tags=["knowledge"])

KNOWLEDGE_DIR = Path(__file__).parent.parent / "data" / "knowledge"


def ensure_knowledge_dir():
    KNOWLEDGE_DIR.mkdir(parents=True, exist_ok=True)
    (KNOWLEDGE_DIR / "public").mkdir(exist_ok=True)
    (KNOWLEDGE_DIR / "personal").mkdir(exist_ok=True)


@router.get("/items")
async def list_items(
    request: Request,
    scope: Optional[str] = None,
    category: Optional[str] = None,
    keyword: Optional[str] = None,
):
    user = await require_login(request)
    async for session in get_session():
        items = await get_knowledge_items(
            session,
            owner_id=user.id,
            scope=scope,
            category=category,
            keyword=keyword,
        )
        result = []
        for item in items:
            result.append({
                "id": item.id,
                "title": item.title,
                "description": item.description,
                "file_path": item.file_path,
                "file_type": item.file_type,
                "file_size": item.file_size,
                "category": item.category,
                "tags": json.loads(item.tags) if item.tags else [],
                "scope": item.scope,
                "owner_id": item.owner_id,
                "task_id": item.task_id,
                "created_at": item.created_at.isoformat() if item.created_at else None,
                "updated_at": item.updated_at.isoformat() if item.updated_at else None,
            })
        return result


@router.get("/items/{item_id}")
async def get_item(item_id: int, request: Request):
    user = await require_login(request)
    async for session in get_session():
        item = await get_knowledge_item_by_id(session, item_id)
        if not item:
            raise HTTPException(status_code=404, detail="知识库条目不存在")
        if item.scope == "personal" and item.owner_id != user.id:
            raise HTTPException(status_code=403, detail="无权访问该条目")
        return {
            "id": item.id,
            "title": item.title,
            "description": item.description,
            "file_path": item.file_path,
            "file_type": item.file_type,
            "file_size": item.file_size,
            "category": item.category,
            "tags": json.loads(item.tags) if item.tags else [],
            "scope": item.scope,
            "owner_id": item.owner_id,
            "task_id": item.task_id,
            "created_at": item.created_at.isoformat() if item.created_at else None,
            "updated_at": item.updated_at.isoformat() if item.updated_at else None,
        }


@router.post("/items")
async def create_item(request: Request):
    user = await require_login(request)
    body = await request.json()
    async for session in get_session():
        item = await create_knowledge_item(
            session,
            title=body["title"],
            owner_id=user.id,
            scope=body.get("scope", "personal"),
            description=body.get("description"),
            category=body.get("category"),
            tags=body.get("tags", []),
            task_id=body.get("task_id"),
        )
        return {"success": True, "id": item.id}


@router.put("/items/{item_id}")
async def update_item(item_id: int, request: Request):
    user = await require_login(request)
    body = await request.json()
    async for session in get_session():
        item = await get_knowledge_item_by_id(session, item_id)
        if not item:
            raise HTTPException(status_code=404, detail="知识库条目不存在")
        if item.owner_id != user.id and user.role != "admin":
            raise HTTPException(status_code=403, detail="无权修改该条目")
        allowed_fields = ["title", "description", "category", "tags", "scope"]
        update_data = {k: v for k, v in body.items() if k in allowed_fields}
        await update_knowledge_item(session, item_id, **update_data)
        return {"success": True, "message": "条目已更新"}


@router.delete("/items/{item_id}")
async def delete_item(item_id: int, request: Request):
    user = await require_login(request)
    async for session in get_session():
        item = await get_knowledge_item_by_id(session, item_id)
        if not item:
            raise HTTPException(status_code=404, detail="知识库条目不存在")
        if item.owner_id != user.id and user.role != "admin":
            raise HTTPException(status_code=403, detail="无权删除该条目")
        if item.file_path:
            file_full = KNOWLEDGE_DIR / item.file_path
            if file_full.exists():
                file_full.unlink()
        await delete_knowledge_item(session, item_id)
        return {"success": True, "message": "条目已删除"}


@router.post("/upload")
async def upload_file(
    request: Request,
    file: UploadFile = File(...),
    title: str = Form(...),
    description: str = Form(""),
    category: str = Form(""),
    scope: str = Form("personal"),
    tags: str = Form("[]"),
):
    user = await require_login(request)
    ensure_knowledge_dir()

    sub_dir = "public" if scope == "public" else "personal"
    user_dir = KNOWLEDGE_DIR / sub_dir / str(user.id)
    user_dir.mkdir(parents=True, exist_ok=True)

    file_ext = Path(file.filename).suffix if file.filename else ""
    safe_name = f"{int(__import__('time').time())}_{file.filename}"
    file_path = user_dir / safe_name
    content = await file.read()
    file_path.write_bytes(content)

    relative_path = f"{sub_dir}/{user.id}/{safe_name}"

    async for session in get_session():
        item = await create_knowledge_item(
            session,
            title=title,
            owner_id=user.id,
            scope=scope,
            description=description,
            file_path=relative_path,
            file_type=file.content_type or file_ext,
            file_size=len(content),
            category=category,
            tags=json.loads(tags) if tags else [],
        )
        return {"success": True, "id": item.id, "file_path": relative_path}


@router.get("/download/{item_id}")
async def download_file(item_id: int, request: Request):
    user = await require_login(request)
    async for session in get_session():
        item = await get_knowledge_item_by_id(session, item_id)
        if not item:
            raise HTTPException(status_code=404, detail="条目不存在")
        if item.scope == "personal" and item.owner_id != user.id:
            raise HTTPException(status_code=403, detail="无权下载")
        if not item.file_path:
            raise HTTPException(status_code=404, detail="无附件")
        full_path = KNOWLEDGE_DIR / item.file_path
        if not full_path.exists():
            raise HTTPException(status_code=404, detail="文件不存在")
        return FileResponse(
            path=str(full_path),
            filename=Path(item.file_path).name,
            media_type="application/octet-stream",
        )


@router.get("/categories")
async def list_categories(request: Request):
    user = await require_login(request)
    async for session in get_session():
        items = await get_knowledge_items(session, owner_id=user.id)
        categories = sorted(set(i.category for i in items if i.category))
        return categories
