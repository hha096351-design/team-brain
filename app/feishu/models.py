from typing import Optional, List
from pydantic import BaseModel


class FeishuMessage(BaseModel):
    message_id: str
    chat_id: str
    chat_type: str
    sender_id: str
    content: str
    message_type: str
    create_time: str


class FeishuEvent(BaseModel):
    event_id: str
    event_type: str
    create_time: str
    token: str
    event: dict


class FeishuUser(BaseModel):
    open_id: str
    name: Optional[str] = None
    union_id: Optional[str] = None


class FeishuReplyRequest(BaseModel):
    message_id: str
    content: str
    msg_type: str = "text"


class FeishuCreateRequest(BaseModel):
    receive_id: str
    content: str
    msg_type: str = "text"
    receive_id_type: str = "open_id"
