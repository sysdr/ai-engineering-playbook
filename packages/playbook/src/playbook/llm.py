"""Provider-neutral model client (built in Chapter 11).

`complete()` routes a model alias ("fast", "smart", or a full model id) through
LiteLLM, so chapters can switch providers with one setting. Tests use FakeLLM.
"""
from __future__ import annotations
import os
from dataclasses import dataclass

ALIASES = {
    "fast": os.getenv("PLAYBOOK_FAST_MODEL", "anthropic/claude-haiku-5-5"),
    "smart": os.getenv("PLAYBOOK_SMART_MODEL", "anthropic/claude-sonnet-5-5"),
}

@dataclass
class Reply:
    text: str
    input_tokens: int = 0
    output_tokens: int = 0
    cost: float = 0.0          # USD, as reported by the gateway

def complete(model: str, system: str, user: str, max_tokens: int = 1024,
             temperature: float = 0.0) -> Reply:
    import litellm  # imported lazily so offline tests need no provider SDKs
    resp = litellm.completion(
        model=ALIASES.get(model, model),
        messages=[{"role": "system", "content": system},
                  {"role": "user", "content": user}],
        max_tokens=max_tokens, temperature=temperature)
    usage = resp.usage
    return Reply(text=resp.choices[0].message.content or "",
                 input_tokens=usage.prompt_tokens,
                 output_tokens=usage.completion_tokens,
                 cost=litellm.completion_cost(resp) or 0.0)
