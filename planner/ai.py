"""Model access, kept deliberately small and provider-agnostic.

The product must work with whatever model the operator has: an OpenAI-compatible endpoint (OpenAI,
OpenRouter, vLLM, Ollama), Anthropic's messages API, or nothing at all. With nothing configured the
planner still produces a framework draft — it never pretends a model wrote something it did not.

Configuration (environment):
    PLANNER_AI_PROVIDER   openai | anthropic | none            (default: inferred from the key)
    PLANNER_AI_MODEL      model id, a comma-separated fallback list, or "auto"
    PLANNER_AI_KEY        API key (never logged, never returned to a client)
    PLANNER_AI_BASE_URL   override, e.g. http://localhost:11434/v1 for Ollama
    PLANNER_AI_TIMEOUT    seconds per request (default 120)
    PLANNER_AI_SECTIONED  1 = write the twelve sections in twelve calls (default: on for a chain)

A keyless gateway — anything that speaks the OpenAI shape, like a local FreeLLMAPI on
http://127.0.0.1:31415/v1 — needs no key at all: set the base URL and the model list, and leave
PLANNER_AI_KEY empty. Free models are slow and flaky in the way free things are, so a list is tried
in order and the model that answers is promoted to the front for the rest of the process.
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

NO_KEY = {"", "none", "no-key", "nokey", "-"}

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


def env_config() -> dict:
    """One reading of the environment, shared by Model, Chain and the CLI check."""
    provider = (os.environ.get("PLANNER_AI_PROVIDER") or "").strip().lower()
    key = (os.environ.get("PLANNER_AI_KEY") or os.environ.get("OPENAI_API_KEY")
           or os.environ.get("ANTHROPIC_API_KEY") or "").strip()
    if key.lower() in NO_KEY:
        key = ""
    raw_names = (os.environ.get("PLANNER_AI_MODEL") or "").strip()
    names = [part.strip() for part in raw_names.split(",") if part.strip()]
    base = (os.environ.get("PLANNER_AI_BASE_URL") or "").strip()
    timeout = int(os.environ.get("PLANNER_AI_TIMEOUT") or 120)
    auto = any(name.lower() == "auto" for name in names)
    names = [name for name in names if name.lower() != "auto"]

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
    if provider != "none" and not names and not auto:
        raise ModelError("PLANNER_AI_MODEL is required when a provider is configured")
    if provider != "none" and not key and not base:
        raise ModelError("PLANNER_AI_KEY (or PLANNER_AI_BASE_URL for a keyless local gateway) is required")
    return {"provider": provider, "key": key, "names": names, "auto": auto,
            "base": (base or DEFAULT_BASE.get(provider, "")).rstrip("/"), "timeout": timeout}


def list_models(model: "Model") -> List[str]:
    """The ids an OpenAI-compatible endpoint advertises. Keyless gateways answer this too."""
    url = f"{model.base_url}/models"
    request = urllib.request.Request(url, headers=model.headers(), method="GET")
    try:
        with urllib.request.urlopen(request, timeout=min(model.timeout, 30)) as response:
            body = json.loads(response.read().decode())
    except urllib.error.HTTPError as error:
        raise ModelError(f"the endpoint answered {error.code} when asked for its models") from None
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        raise ModelError(f"could not reach {url}: {model._scrub(str(error))}") from None
    except json.JSONDecodeError:
        raise ModelError("the endpoint's model list was not JSON") from None
    rows = body.get("data") if isinstance(body, dict) else body
    ids = []
    for row in rows or []:
        if isinstance(row, dict):
            name = row.get("id") or row.get("name")
        else:
            name = row
        if isinstance(name, str) and name.strip():
            ids.append(name.strip())
    return ids


@dataclass
class Chain:
    """The models this deployment may use, in the order it will try them.

    Free and keyless endpoints are slow and they fail: this is the part that makes a plan still
    arrive when the first model returns a 500, prose instead of JSON, or nothing at all. The model
    that answered is moved to the front, so the rest of the process starts where success was.
    """

    candidates: List[Model] = field(default_factory=list)
    auto: bool = False
    discovered: bool = False
    attempts: int = 4
    hint: str = ""          # the configured provider, before discovery finds a model to name

    # -- construction
    @classmethod
    def from_env(cls) -> "Chain":
        config = env_config()
        if config["provider"] == "none":
            return cls()
        seed = Model(provider=config["provider"], name="", key=config["key"],
                     base_url=config["base"], timeout=config["timeout"])
        candidates = [Model(provider=seed.provider, name=name, key=seed.key,
                            base_url=seed.base_url, timeout=seed.timeout) for name in config["names"]]
        attempts = int(os.environ.get("PLANNER_AI_ATTEMPTS") or 4)
        return cls(candidates=candidates, auto=config["auto"], attempts=max(1, attempts),
                   hint=config["provider"])

    # -- properties the rest of the code reads
    @property
    def available(self) -> bool:
        return bool(self.candidates) or self.auto

    @property
    def multi(self) -> bool:
        return self.auto or len(self.candidates) > 1

    @property
    def name(self) -> str:
        return self.candidates[0].name if self.candidates else ("auto" if self.auto else "")

    @property
    def provider(self) -> str:
        if self.candidates:
            return self.candidates[0].provider
        return self.hint or "none"

    @property
    def base_url(self) -> str:
        return self.candidates[0].base_url if self.candidates else ""

    @property
    def timeout(self) -> int:
        return self.candidates[0].timeout if self.candidates else 120

    @property
    def usage(self) -> Usage:
        total = Usage(model=self.name, provider=self.provider)
        for model in self.candidates:
            total.prompt_chars += model.usage.prompt_chars
            total.completion_chars += model.usage.completion_chars
            total.calls += model.usage.calls
            total.seconds += model.usage.seconds
        return total

    def describe(self) -> dict:
        return {"available": self.available, "provider": self.provider,
                "model": self.name, "models": [model.name for model in self.candidates],
                "auto": self.auto, "sectioned": sectioned(self),
                "discovered": self.discovered}

    # -- calls
    def _ordered(self) -> List[Model]:
        if not self.candidates and self.auto:
            self._discover()
        return self.candidates

    def _discover(self) -> None:
        config = env_config()
        seed = Model(provider=config["provider"], name="", key=config["key"],
                     base_url=config["base"], timeout=config["timeout"])
        ids = list_models(seed)
        if not ids:
            raise ModelError("the endpoint listed no models")
        self.candidates = [Model(provider=seed.provider, name=name, key=seed.key,
                                 base_url=seed.base_url, timeout=seed.timeout)
                           for name in ids[: self.attempts]]
        self.discovered = True

    def _promote(self, model: Model) -> None:
        if self.candidates and self.candidates[0] is not model:
            self.candidates.remove(model)
            self.candidates.insert(0, model)

    def complete(self, system: str, user: str, max_tokens: int = 6000,
                 temperature: float = 0.3, retries: int = 0) -> str:
        """Try each model once. In a chain the next model *is* the retry — waiting 3 seconds for a
        provider that already failed is time the user spends watching a progress bar."""
        if not self.available:
            raise ModelError("no model is configured")
        errors: List[str] = []
        for model in list(self._ordered()):
            try:
                text = model.complete(system, user, max_tokens, temperature, retries=retries)
            except ModelError as error:
                errors.append(f"{model.name or 'endpoint'}: {error}")
                continue
            if not (text or "").strip():
                errors.append(f"{model.name}: the model returned nothing")
                continue
            self._promote(model)
            return text
        raise ModelError("every configured model failed — " + "; ".join(errors)[:900])

    def complete_json(self, system: str, user: str, max_tokens: int = 6000) -> Tuple[dict, str]:
        if not self.available:
            raise ModelError("no model is configured")
        errors: List[str] = []
        for model in list(self._ordered()):
            try:
                parsed, raw = model.complete_json(system, user, max_tokens=max_tokens, retries=0)
            except ModelError as error:
                errors.append(f"{model.name or 'endpoint'}: {error}")
                continue
            self._promote(model)
            return parsed, raw
        raise ModelError("every configured model failed — " + "; ".join(errors)[:900])


def sectioned(model: object) -> bool:
    """Twelve small calls beat one enormous one on a free model; a single strong model can do either."""
    override = (os.environ.get("PLANNER_AI_SECTIONED") or "").strip()
    if override in ("0", "false", "no"):
        return False
    if override in ("1", "true", "yes"):
        return True
    return bool(getattr(model, "multi", False))


def load() -> "Chain":
    """The chain this process should use. Never raises for a bad environment: an unusable
    configuration becomes an unavailable chain, and the product says so instead of crashing."""
    try:
        return Chain.from_env()
    except ModelError:
        return Chain()


def probe(model: "Model", prompt: str = 'Reply with only the JSON {"ok": true}.') -> dict:
    """One real call, so an operator can see whether a keyless model actually works."""
    started = time.time()
    try:
        text = model.complete(prompt, "Answer with JSON only.", max_tokens=40, temperature=0, retries=0)
        return {"model": model.name, "ok": True, "seconds": round(time.time() - started, 2),
                "reply": text.strip()[:120]}
    except ModelError as error:
        return {"model": model.name, "ok": False, "seconds": round(time.time() - started, 2),
                "error": str(error)[:300]}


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
        config = env_config()
        names = config["names"]
        if config["provider"] == "none":
            return cls(provider="none")
        if not names:
            raise ModelError("PLANNER_AI_MODEL is required when a provider is configured")
        model = cls(provider=config["provider"], name=names[0], key=config["key"],
                    base_url=config["base"], timeout=config["timeout"])
        model.usage.model = names[0]
        model.usage.provider = config["provider"]
        return model

    def headers(self) -> dict:
        if self.provider == "anthropic":
            return {"content-type": "application/json", "anthropic-version": "2023-06-01",
                    "x-api-key": self.key}
        headers = {"content-type": "application/json"}
        if self.key:                       # a keyless gateway must not be sent a fake bearer token
            headers["authorization"] = f"Bearer {self.key}"
        return headers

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

    def complete_json(self, system: str, user: str, max_tokens: int = 6000,
                      retries: int = 2) -> Tuple[dict, str]:
        """A completion that must be JSON. Returns (parsed, raw). Raises ModelError."""
        raw = self.complete(system, user, max_tokens=max_tokens, retries=retries)
        text = _strip_fences(raw)
        try:
            return json.loads(text), raw
        except json.JSONDecodeError as error:
            # One repair attempt, quoting the failure rather than guessing.
            repair = (user + "\n\nYour previous answer was not valid JSON: " + str(error) +
                      "\nReturn only the JSON object, no prose, no code fences.")
            raw = self.complete(system, repair, max_tokens=max_tokens, retries=retries)
            try:
                return json.loads(_strip_fences(raw)), raw
            except json.JSONDecodeError:
                raise ModelError("the model did not return valid JSON twice") from None

    def _call(self, system: str, user: str, max_tokens: int, temperature: float) -> str:
        if self.provider == "anthropic":
            url = f"{self.base_url}/messages"
            payload = {"model": self.name, "max_tokens": max_tokens, "temperature": temperature,
                       "system": system, "messages": [{"role": "user", "content": user}]}
            headers = self.headers()
        else:
            url = f"{self.base_url}/chat/completions"
            payload = {"model": self.name, "max_tokens": max_tokens, "temperature": temperature,
                       "response_format": {"type": "json_object"},
                       "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
            headers = self.headers()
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
