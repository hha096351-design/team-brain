import httpx
import asyncio
from typing import List, Dict, Optional, AsyncGenerator
from loguru import logger
from app.config import settings


class LLMClient:
    def __init__(self):
        self.provider = settings.llm.provider
        self.model = settings.llm.model
        self.temperature = settings.llm.temperature
        self.max_tokens = settings.llm.max_tokens
        self.api_key = settings.llm.api_key
        self.base_url = settings.llm.base_url

    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = None,
        max_tokens: int = None,
    ) -> str:
        for attempt in range(3):
            try:
                async with httpx.AsyncClient(timeout=60.0) as client:
                    resp = await client.post(
                        f"{self.base_url}/chat/completions",
                        headers={
                            "Authorization": f"Bearer {self.api_key}",
                            "Content-Type": "application/json",
                        },
                        json={
                            "model": self.model,
                            "messages": messages,
                            "temperature": temperature or self.temperature,
                            "max_tokens": max_tokens or self.max_tokens,
                        },
                    )
                    data = resp.json()
                    if "error" in data:
                        raise Exception(data["error"])
                    return data["choices"][0]["message"]["content"]
            except Exception as e:
                logger.error(f"LLM call failed (attempt {attempt + 1}): {e}")
                if attempt < 2:
                    await asyncio.sleep(2 ** attempt)
                else:
                    raise

    async def chat_stream(
        self,
        messages: List[Dict[str, str]],
        temperature: float = None,
        max_tokens: int = None,
    ) -> AsyncGenerator[str, None]:
        for attempt in range(3):
            try:
                async with httpx.AsyncClient(timeout=60.0) as client:
                    async with client.stream(
                        "POST",
                        f"{self.base_url}/chat/completions",
                        headers={
                            "Authorization": f"Bearer {self.api_key}",
                            "Content-Type": "application/json",
                        },
                        json={
                            "model": self.model,
                            "messages": messages,
                            "temperature": temperature or self.temperature,
                            "max_tokens": max_tokens or self.max_tokens,
                            "stream": True,
                        },
                    ) as resp:
                        async for line in resp.aiter_lines():
                            if line.startswith("data: "):
                                line = line[6:]
                            if line.strip() == "[DONE]":
                                break
                            if not line.strip():
                                continue
                            try:
                                import json
                                chunk = json.loads(line)
                                delta = chunk["choices"][0].get("delta", {})
                                content = delta.get("content", "")
                                if content:
                                    yield content
                            except Exception:
                                continue
                return
            except Exception as e:
                logger.error(f"LLM stream failed (attempt {attempt + 1}): {e}")
                if attempt < 2:
                    await asyncio.sleep(2 ** attempt)
                else:
                    raise


llm_client = LLMClient()
