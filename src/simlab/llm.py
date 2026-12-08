"""Minimal Ollama client (stdlib only) with JSON-schema structured output."""

from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any

# How a config's `think` value maps to Ollama's `think` request field.
# "default" leaves the field out and lets the model do what it normally does.
THINK_VALUES: dict[str, Any] = {
    "default": None,
    "off": False,
    "on": True,
    "low": "low",
    "medium": "medium",
    "high": "high",
}


class LLMError(Exception):
    pass


@dataclass
class ModelSpec:
    name: str
    think: str = "default"
    label: str | None = None  # display name for charts, e.g. "Qwen 3.5 9B"
    options: dict[str, Any] = field(default_factory=dict)

    @property
    def display(self) -> str:
        return self.label or self.name


@dataclass
class ChatResult:
    data: dict[str, Any] | None
    raw: str
    thinking: str
    eval_count: int
    seconds: float


class OllamaClient:
    def __init__(self, host: str = "http://127.0.0.1:11434", timeout: float = 600):
        self.host = host.rstrip("/")
        self.timeout = timeout

    # -- plumbing ---------------------------------------------------------
    def _request(self, path: str, payload: dict | None = None) -> dict:
        data = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request(
            self.host + path,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST" if payload is not None else "GET",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return json.loads(resp.read())
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")
            try:
                msg = json.loads(body).get("error", body)
            except json.JSONDecodeError:
                msg = body
            raise LLMError(f"HTTP {e.code}: {msg}") from None
        except urllib.error.URLError as e:
            raise LLMError(
                f"Cannot reach Ollama at {self.host} ({e.reason}). Is it running? Try: ollama serve"
            ) from None

    def version(self) -> str:
        return self._request("/api/version")["version"]

    def list_models(self) -> set[str]:
        tags = self._request("/api/tags").get("models", [])
        names = set()
        for m in tags:
            names.add(m["name"])
            if m["name"].endswith(":latest"):
                names.add(m["name"].removesuffix(":latest"))
        return names

    def loaded_bytes(self, model: str) -> int:
        """Memory the loaded model currently takes (0 if it is not loaded)."""
        for m in self._request("/api/ps").get("models", []):
            if m.get("name") in (model, f"{model}:latest") or m.get("model") == model:
                return int(m.get("size", 0))
        return 0

    def unload(self, model: str) -> None:
        """Free the model's memory. Nothing is deleted; the next call loads it again."""
        self._request("/api/generate", {"model": model, "keep_alive": 0})

    # -- main call --------------------------------------------------------
    def chat_json(
        self,
        model: ModelSpec,
        system: str | None,
        user: str,
        schema: dict,
        *,
        seed: int,
        temperature: float,
        max_tokens: int,
    ) -> ChatResult:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": user})

        payload: dict[str, Any] = {
            "model": model.name,
            "messages": messages,
            "stream": False,
            "format": schema,
            "options": {
                "temperature": temperature,
                "seed": seed,
                "num_predict": max_tokens,
                **model.options,
            },
        }
        think = THINK_VALUES.get(model.think, None)
        if think is not None:
            payload["think"] = think

        t0 = time.time()
        try:
            resp = self._request("/api/chat", payload)
        except LLMError as e:
            # Models without a thinking mode reject the `think` field: retry without it.
            if "think" in payload and "think" in str(e).lower():
                payload.pop("think")
                resp = self._request("/api/chat", payload)
            else:
                raise
        msg = resp.get("message", {})
        raw = msg.get("content", "") or ""
        return ChatResult(
            data=parse_json(raw),
            raw=raw,
            thinking=msg.get("thinking", "") or "",
            eval_count=resp.get("eval_count", 0),
            seconds=time.time() - t0,
        )


def parse_json(text: str) -> dict | None:
    """Parse a JSON object, tolerating code fences or text around it."""
    text = text.strip()
    try:
        obj = json.loads(text)
        return obj if isinstance(obj, dict) else None
    except json.JSONDecodeError:
        pass
    m = re.search(r"\{.*\}", text, re.S)
    if m:
        try:
            obj = json.loads(m.group(0))
            return obj if isinstance(obj, dict) else None
        except json.JSONDecodeError:
            return None
    return None
