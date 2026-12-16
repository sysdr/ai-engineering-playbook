"""A playbook.llm backend for any OpenAI-compatible server: Ollama, llama.cpp, LM Studio or vLLM."""

from __future__ import annotations

import json
import os
import urllib.request
from typing import Iterator

from playbook import llm


# --8<-- [start:backend]
class LocalBackend:
    def __init__(self, base_url: str | None = None, model: str | None = None,
                 timeout: float = 120):
        base = base_url or os.getenv("LOCAL_BASE_URL", "http://localhost:11434/v1")
        self.base = base.rstrip("/")
        self.model = model or os.getenv("LOCAL_MODEL", "qwen3:8b")   # (1) whatever you pulled
        self.timeout = timeout

    def _post(self, body: dict):
        req = urllib.request.Request(self.base + "/chat/completions",
                                     json.dumps(body).encode(),
                                     {"Content-Type": "application/json"})
        return urllib.request.urlopen(req, timeout=self.timeout)

    def complete(self, model, msgs, max_tokens, temperature) -> llm.Reply:
        body = {"model": self.model, "messages": msgs, "max_tokens": max_tokens,
                "temperature": temperature}                           # (2) the same request shape
        with self._post(body) as r:
            data = json.load(r)
        u = data.get("usage", {})
        text = data["choices"][0]["message"]["content"] or ""
        return llm.Reply(text, u.get("prompt_tokens", 0),
                         u.get("completion_tokens", 0), 0.0)           # (3)

    def chat(self, model, msgs, tools, max_tokens, temperature) -> llm.Reply:
        return self.complete(model, msgs, max_tokens, temperature)

    def stream(self, model, msgs, max_tokens, temperature) -> Iterator[str]:
        body = {"model": self.model, "messages": msgs, "max_tokens": max_tokens,
                "temperature": temperature, "stream": True}
        with self._post(body) as r:
            for line in r:                                           # (4) server-sent events
                line = line.decode().strip()
                if line.startswith("data: ") and line != "data: [DONE]":
                    delta = json.loads(line[6:])["choices"][0]["delta"].get("content")
                    if delta:
                        yield delta
# --8<-- [end:backend]
