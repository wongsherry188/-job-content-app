"""LLM 调用封装。"""

from __future__ import annotations

import json
import time
from typing import Optional

from openai import OpenAI


class LLMClient:
    """轻量 LLM 调用封装。"""

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.deepseek.com",
        default_model: str = "deepseek-chat",
        max_retries: int = 3,
    ):
        self.api_key = api_key
        self.base_url = base_url
        self.default_model = default_model
        self.max_retries = max_retries
        self._client = OpenAI(api_key=api_key, base_url=base_url)

    def _call_with_retry(self, **kwargs) -> str:
        last_error = None
        for attempt in range(self.max_retries):
            try:
                resp = self._client.chat.completions.create(**kwargs)
                content = resp.choices[0].message.content or ""
                return content.strip()
            except Exception as e:
                last_error = e
                err_str = str(e).lower()
                if "429" in err_str or "overloaded" in err_str or "timeout" in err_str:
                    wait = 2 ** (attempt + 1)
                    if attempt < self.max_retries - 1:
                        time.sleep(wait)
                        continue
                raise
        raise last_error

    def _extract_json_block(self, raw: str) -> str:
        raw = raw.strip()
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[-1]
            if raw.endswith("```"):
                raw = raw[:-3]
        start = raw.find("{")
        end = raw.rfind("}")
        if start >= 0 and end > start:
            raw = raw[start : end + 1]
        return raw.strip()

    def extract_json(
        self,
        system_prompt: str,
        user_message: str,
        model: Optional[str] = None,
        temperature: float = 0.0,
        max_tokens: int = 2048,
    ) -> dict:
        raw = self._call_with_retry(
            model=model or self.default_model,
            temperature=temperature,
            max_tokens=max_tokens,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
        )
        return json.loads(self._extract_json_block(raw))

    def generate(
        self,
        system_prompt: str,
        user_message: str,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> str:
        return self._call_with_retry(
            model=model or self.default_model,
            temperature=temperature,
            max_tokens=max_tokens,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
        )

    def generate_with_history(
        self,
        system_prompt: str,
        messages: list[dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> str:
        full_messages = [{"role": "system", "content": system_prompt}] + messages
        return self._call_with_retry(
            model=model or self.default_model,
            temperature=temperature,
            max_tokens=max_tokens,
            messages=full_messages,
        )
