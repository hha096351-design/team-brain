"""
成果提交与审核 API 路由
"""

import json
import os
from pathlib import Path
from fastapi import APIRouter, Request, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse
from typing import Optional
from app.db.database import get_session
from app.db.crud import (
    create_submission, get_submission_by_id, get_submissions,
    update_submission, get_task_by_id, get_knowledge_item_by_id,
    create_knowledge_item,
)
from app.auth import require_login
from agent.config.settings import get_settings

router = APIRouter(prefix="/api/submissions", tags=["submissions"])

SUBMISSIONS_DIR = Path(__file__).parent.parent / "data" / "submissions"


def ensure_submissions_dir():
    SUBMISSIONS_DIR.mkdir(parents=True, exist_ok=True)


async def run_ai_review(submission_id: int, content: str, title: str) -> dict:
    try:
        import httpx
        settings = get_settings()

        prompt = f"""你是一个专业的成果审核助手。请对以下提交内容进行审核，给出评分和建议。

提交标题：{title}
提交内容：
{content}

请从以下维度进行评估：
1. 完整性（0-100分）
2. 质量（0-100分）
3. 创新性（0-100分）

请以JSON格式返回结果：
{{
    "completeness_score": 分数,
    "quality_score": 分数,
    "innovation_score": 分数,
    "overall_score": 总分,
    "suggestions": ["建议1", "建议2"],
    "summary": "总体评价"
}}"""

        llm_config = settings.llm
        provider_config = llm_config.providers.get(llm_config.provider)
        if not provider_config:
            return {"error": "LLM未配置"}

        url = f"{provider_config.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {provider_config.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": llm_config.model,
            "messages": [
                {"role": "system", "content": "你是专业的成果审核助手，输出纯JSON格式。"},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.3,
            "max_tokens": 2000,
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
            result_text = data["choices"][0]["message"]["content"]

            import re
            json_match = re.search(r'\{[\s\S]*\}', result_text)
            if json_match:
                return json.loads(json_match.group())
            return {"summary": result_text, "overall_score": 0}
    except Exception as e:
        return {"error": str(e)}


@router.get("/items")
async def list_submissions(
    request: Request,
    task_id: Optional[int] = None,
    status: Optional[str] = None,
):
    user = await require_login(request)
    async for session in get_session():
        kwargs = {}
        if user.role == "member":
            kwargs["submitter_id"] = user.id
        if task_id:
            kwargs["task_id"] = task_id
        if status:
            kwargs["status"] = status
        items = await get_submissions(session, **kwargs)
        return [{
            "id": s.id,
            "title": s.title,
            "description": s.description,
            "content": s.content[:200] + "..." if s.content and len(s.content) > 200 else s.content,
            "file_path": s.file_path,
            "submitter_id": s.submitter_id,
            "task_id": s.task_id,
            "subtask_id": s.subtask_id,
            "status": s.status,
            "ai_review_result": json.loads(s.ai_review_result) if s.ai_review_result else None,
            "human_review_result": json.loads(s.human_review_result) if s.human_review_result else None,
            "reviewer_id": s.reviewer_id,
            "created_at": s.created_at.isoformat() if s.created_at else None,
        } for s in items]


@router.get("/items/{item_id}")
async def get_submission_detail(item_id: int, request: Request):
    user = await require_login(request)
    async for session in get_session():
        s = await get_submission_by_id(session, item_id)
        if not s:
            raise HTTPException(status_code=404, detail="提交不存在")
        if user.role == "member" and s.submitter_id != user.id:
            raise HTTPException(status_code=403, detail="无权查看")
        return {
            "id": s.id,
            "title": s.title,
            "description": s.description,
            "content": s.content,
            "file_path": s.file_path,
            "submitter_id": s.submitter_id,
            "task_id": s.task_id,
            "subtask_id": s.subtask_id,
            "status": s.status,
            "ai_review_result": json.loads(s.ai_review_result) if s.ai_review_result else None,
            "human_review_result": json.loads(s.human_review_result) if s.human_review_result else None,
            "reviewer_id": s.reviewer_id,
            "knowledge_item_id": s.knowledge_item_id,
            "created_at": s.created_at.isoformat() if s.created_at else None,
            "updated_at": s.updated_at.isoformat() if s.updated_at else None,
        }


@router.post("/items")
async def create_new_submission(request: Request):
    user = await require_login(request)
    body = await request.json()
    async for session in get_session():
        task = await get_task_by_id(session, body["task_id"])
        if not task:
            raise HTTPException(status_code=404, detail="任务不存在")
        submission = await create_submission(
            session,
            title=body["title"],
            submitter_id=user.id,
            task_id=body["task_id"],
            description=body.get("description"),
            content=body.get("content"),
            subtask_id=body.get("subtask_id"),
        )
        return {"success": True, "id": submission.id}


@router.post("/upload")
async def upload_submission(
    request: Request,
    file: UploadFile = File(...),
    title: str = Form(...),
    task_id: int = Form(...),
    description: str = Form(""),
    subtask_id: Optional[int] = Form(None),
):
    user = await require_login(request)
    ensure_submissions_dir()

    user_dir = SUBMISSIONS_DIR / str(user.id)
    user_dir.mkdir(parents=True, exist_ok=True)

    safe_name = f"{int(__import__('time').time())}_{file.filename}"
    file_path = user_dir / safe_name
    content = await file.read()
    file_path.write_bytes(content)

    relative_path = f"{user.id}/{safe_name}"

    async for session in get_session():
        submission = await create_submission(
            session,
            title=title,
            submitter_id=user.id,
            task_id=task_id,
            description=description,
            file_path=relative_path,
            subtask_id=subtask_id,
        )
        return {"success": True, "id": submission.id, "file_path": relative_path}


@router.post("/{submission_id}/ai-review")
async def trigger_ai_review(submission_id: int, request: Request):
    user = await require_login(request)
    async for session in get_session():
        s = await get_submission_by_id(session, submission_id)
        if not s:
            raise HTTPException(status_code=404, detail="提交不存在")
        if s.status not in ("submitted", "ai_reviewed"):
            raise HTTPException(status_code=400, detail="该提交状态不允许AI审核")

        review_content = s.content or s.description or s.title
        result = await run_ai_review(submission_id, review_content, s.title)

        new_status = "ai_reviewed"
        await update_submission(
            session, submission_id,
            status=new_status,
            ai_review_result=json.dumps(result, ensure_ascii=False),
        )
        return {"success": True, "review_result": result}


@router.post("/{submission_id}/human-review")
async def human_review(submission_id: int, request: Request):
    user = await require_login(request)
    if user.role not in ("admin", "captain"):
        raise HTTPException(status_code=403, detail="无审核权限")
    body = await request.json()

    async for session in get_session():
        s = await get_submission_by_id(session, submission_id)
        if not s:
            raise HTTPException(status_code=404, detail="提交不存在")

        review_result = {
            "reviewer": user.display_name,
            "approved": body.get("approved", False),
            "score": body.get("score", 0),
            "comments": body.get("comments", ""),
        }
        new_status = "approved" if body.get("approved") else "rejected"

        knowledge_item_id = None
        if new_status == "approved":
            ki = await create_knowledge_item(
                session,
                title=f"[成果] {s.title}",
                owner_id=s.submitter_id,
                scope="public",
                description=s.description,
                file_path=s.file_path,
                category="成果提交",
                task_id=s.task_id,
            )
            knowledge_item_id = ki.id

        await update_submission(
            session, submission_id,
            status=new_status,
            human_review_result=json.dumps(review_result, ensure_ascii=False),
            reviewer_id=user.id,
            knowledge_item_id=knowledge_item_id,
        )
        return {
            "success": True,
            "status": new_status,
            "knowledge_item_id": knowledge_item_id,
        }
