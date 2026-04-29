import json
import hashlib
from typing import Optional
from fastapi import APIRouter, Request, Response, BackgroundTasks
from loguru import logger
from app.config import settings
from app.feishu.crypto import FeishuCrypto
from app.feishu.models import FeishuEvent
from app.core.router import MessageRouter

router = APIRouter()
crypto = FeishuCrypto(settings.feishu.encrypt_key)
message_router = MessageRouter()

_processed_events = set()


@router.post("/webhook")
async def feishu_webhook(request: Request, background_tasks: BackgroundTasks):
    body = await request.body()
    body_str = body.decode("utf-8")

    timestamp = request.headers.get("X-Lark-Request-Timestamp", "")
    nonce = request.headers.get("X-Lark-Request-Nonce", "")
    signature = request.headers.get("X-Lark-Signature", "")

    if signature:
        if not FeishuCrypto.verify_signature(settings.feishu.verification_token, timestamp, nonce, body_str, signature):
            return Response(status_code=403)

    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        return Response(status_code=400)

    if "challenge" in data:
        return {"challenge": data["challenge"]}

    header = data.get("header", {})
    event_id = header.get("event_id", "")
    event_type = header.get("event_type", "")

    if event_id in _processed_events:
        return {"code": 0}
    _processed_events.add(event_id)

    if len(_processed_events) > 10000:
        _processed_events.clear()

    if event_type == "im.message.receive_v1":
        background_tasks.add_task(process_message_event, data.get("event", {}))

    return {"code": 0}


async def process_message_event(event: dict):
    try:
        message = event.get("message", {})
        sender = event.get("sender", {})

        message_id = message.get("message_id", "")
        chat_id = message.get("chat_id", "")
        chat_type = message.get("chat_type", "")
        message_type = message.get("message_type", "")
        sender_id = sender.get("sender_id", {}).get("open_id", "")

        content_str = message.get("content", "")
        try:
            content = json.loads(content_str)
        except json.JSONDecodeError:
            content = {"text": content_str}

        text = content.get("text", "")

        logger.info(f"Received message from {sender_id}: {text[:50]}...")

        await message_router.route_message(
            sender_id=sender_id,
            message_id=message_id,
            chat_id=chat_id,
            chat_type=chat_type,
            message_type=message_type,
            text=text,
            raw_content=content,
        )

    except Exception as e:
        logger.error(f"Error processing message event: {e}")
