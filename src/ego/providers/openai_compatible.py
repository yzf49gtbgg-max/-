from __future__ import annotations

import json
import os
from urllib.request import Request, urlopen

from .base import NoLanguageModelConfigured


class OpenAICompatibleLanguageModel:
    """OpenAI-compatible chat completions adapter. Credentials stay in environment variables."""

    def __init__(self, base_url: str, model: str, api_key: str, timeout: int = 45):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = api_key
        self.timeout = timeout

    @classmethod
    def from_env(cls) -> "OpenAICompatibleLanguageModel":
        values = [os.getenv(name, "").strip() for name in (
            "EGO_LLM_BASE_URL", "EGO_LLM_MODEL", "EGO_LLM_API_KEY"
        )]
        if not all(values):
            raise NoLanguageModelConfigured(
                "Set EGO_LLM_BASE_URL, EGO_LLM_MODEL and EGO_LLM_API_KEY to enable chat."
            )
        return cls(*values)

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        body = json.dumps({
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.7,
        }).encode("utf-8")
        request = Request(
            f"{self.base_url}/chat/completions",
            data=body,
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                data = json.loads(response.read().decode("utf-8"))
            answer = data["choices"][0]["message"]["content"]
        except Exception as exc:
            raise RuntimeError(f"Language-model request failed: {exc}") from exc
        if not isinstance(answer, str) or not answer.strip():
            raise RuntimeError("Provider returned an empty response.")
        return answer.strip()
