"""Model access, kept deliberately small and provider-agnostic.

The product must work with whatever model the operator has: an OpenAI-compatible endpoint (OpenAI,
OpenRouter, vLLM, Ollama), Anthropic's messages API, or nothing at all. With nothing configured the
planner still produces a framework draft — it never pretends a model wrote something it did not.

Configuration (environment):
    PLANNER_AI_PROVIDER   openai | anthropic | none            (default: inferred from the key)
    PLANNER_AI_MODEL      model id, e.g. gpt-4.1-mini / claude-sonnet-4-5
    PLANNER_AI_KEY        API key (never logged, never returned to a client)
    PLANNER_AI_BASE_URL   override, e.g. http://localhost:11434/v1 for Ollama
    PLANNER_AI_TIMEOUT    seconds per request (default 120)
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

DEFAULT_BASE = {
    "openai": "https://api.openai.com/v1",
    "anthropic": "https://api.anthropic.com/v1",
}


class ModelError(RuntimeError):
    """A model call failed in a way the caller must handle (and can show)."""


@dataclass
class Usage:
    prompt_chars: int = 0
    completion_chars: int = 0
    calls: int = 0
    seconds: float = 0.0
    model: str = ""
    provider: str = ""

    def as_dict(self) -> dict:
        # Token counts are estimated from characters: enough for budgeting, labelled as an estimate.
        return {"provider": self.provider, "model": self.model, "calls": self.calls,
                "prompt_tokens_estimate": self.prompt_chars // 4,
                "completion_tokens_estimate": self.completion_chars // 4,
                "seconds": round(self.seconds, 2)}

    def add(self, prompt: str, completion: str, seconds: float) -> None:
        self.prompt_chars += len(prompt)
        self.completion_chars += len(completion)
        self.calls += 1
        self.seconds += seconds


@dataclass
class Model:
    provider: str = "none"
    name: str = ""
    key: str = ""
    base_url: str = ""
    timeout: int = 120
    usage: Usage = field(default_factory=Usage)

    @classmethod
    def from_env(cls) -> "Model":
        provider = (os.environ.get("PLANNER_AI_PROVIDER") or "").strip().lower()
        key = (os.environ.get("PLANNER_AI_KEY") or os.environ.get("OPENAI_API_KEY")
               or os.environ.get("ANTHROPIC_API_KEY") or "").strip()
        model_name = (os.environ.get("PLANNER_AI_MODEL") or "").strip()
        base = (os.environ.get("PLANNER_AI_BASE_URL") or "").strip()
        timeout = int(os.environ.get("PLANNER_AI_TIMEOUT") or 120)

        if not provider:
            if key.startswith("sk-ant"):
                provider = "anthropic"
            elif key:
                provider = "openai"
            elif base:
                provider = "openai"          # a compatible endpoint that needs no key (local models)
            else:
                provider = "none"
        if provider not in ("openai", "anthropic", "none"):
            raise ModelError(f"unknown PLANNER_AI_PROVIDER {provider!r}; use openai, anthropic or none")
        if provider != "none" and not model_name:
            raise ModelError("PLANNER_AI_MODEL is required when a provider is configured")
        if provider != "none" and not key and not base:
            raise ModelError("PLANNER_AI_KEY (or PLANNER_AI_BASE_URL for a local model) is required")
        base = base or DEFAULT_BASE.get(provider, "")
        model = cls(provider=provider, name=model_name, key=key, base_url=base.rstrip("/"), timeout=timeout)
        model.usage.model = model_name
        model.usage.provider = provider
        return model

    @property
    def available(self) -> bool:
        return self.provider != "none"

    def describe(self) -> dict:
        return {"available": self.available, "provider": self.provider, "model": self.name,
                "base_url": self.base_url if self.available else ""}

    # ------------------------------------------------------------------ calls
    def complete(self, system: str, user: str, max_tokens: int = 6000,
                 temperature: float = 0.3, retries: int = 2) -> str:
        """One completion. Raises ModelError with a message safe to show a user."""
        if not self.available:
            raise ModelError("no model is configured")
        last: Optional[Exception] = None
        for attempt in range(retries + 1):
            started = time.time()
            try:
                text = self._call(system, user, max_tokens, temperature)
            except urllib.error.HTTPError as error:
                body = ""
                try:
                    body = error.read().decode("utf-8", "replace")[:400]
                except Exception:  # pragma: no cover - best effort
                    pass
                if error.code in (429, 500, 502, 503, 504) and attempt < retries:
                    time.sleep(1.5 * (attempt + 1))
                    last = ModelError(f"model endpoint returned {error.code}")
                    continue
                raise ModelError(f"model endpoint returned {error.code}: {self._scrub(body)}") from None
            except (urllib.error.URLError, TimeoutError, OSError) as error:
                if attempt < retries:
                    time.sleep(1.5 * (attempt + 1))
                    last = error
                    continue
                raise ModelError(f"could not reach the model endpoint: {self._scrub(str(error))}") from None
            self.usage.add(system + user, text, time.time() - started)
            return text
        raise ModelError(f"model call failed after {retries + 1} attempts: {self._scrub(str(last))}")

    def complete_json(self, system: str, user: str, max_tokens: int = 6000) -> Tuple[dict, str]:
        """A completion that must be JSON. Returns (parsed, raw). Raises ModelError."""
        raw = self.complete(system, user, max_tokens=max_tokens)
        text = _strip_fences(raw)
        try:
            return json.loads(text), raw
        except json.JSONDecodeError as error:
            # One repair attempt, quoting the failure rather than guessing.
            repair = (user + "\n\nYour previous answer was not valid JSON: " + str(error) +
                      "\nReturn only the JSON object, no prose, no code fences.")
            raw = self.complete(system, repair, max_tokens=max_tokens)
            try:
                return json.loads(_strip_fences(raw)), raw
            except json.JSONDecodeError:
                raise ModelError("the model did not return valid JSON twice") from None

    def _call(self, system: str, user: str, max_tokens: int, temperature: float) -> str:
        if self.provider == "anthropic":
            url = f"{self.base_url}/messages"
            payload = {"model": self.name, "max_tokens": max_tokens, "temperature": temperature,
                       "system": system, "messages": [{"role": "user", "content": user}]}
            headers = {"content-type": "application/json", "anthropic-version": "2023-06-01",
                       "x-api-key": self.key}
        else:
            url = f"{self.base_url}/chat/completions"
            payload = {"model": self.name, "max_tokens": max_tokens, "temperature": temperature,
                       "response_format": {"type": "json_object"},
                       "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
            headers = {"content-type": "application/json"}
            if self.key:
                headers["authorization"] = f"Bearer {self.key}"
        request = urllib.request.Request(url, data=json.dumps(payload).encode(), headers=headers, method="POST")
        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            body = json.loads(response.read().decode())
        if self.provider == "anthropic":
            blocks = body.get("content") or []
            return "".join(block.get("text", "") for block in blocks if block.get("type") == "text")
        choices = body.get("choices") or []
        if not choices:
            raise ModelError("model returned no choices")
        return (choices[0].get("message") or {}).get("content") or ""

    def _scrub(self, text: str) -> str:
        """Never let a key reach a log or an error message."""
        if self.key and self.key in text:
            text = text.replace(self.key, "[redacted]")
        return text[:400]


def _strip_fences(text: str) -> str:
    text = (text or "").strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        while lines and lines[-1].strip().startswith("```"):
            lines.pop()
        text = "\n".join(lines)
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        text = text[start:end + 1]
    return text


def prompt_language_note() -> str:
    return "Write in plain English. No marketing superlatives, no invented statistics."
