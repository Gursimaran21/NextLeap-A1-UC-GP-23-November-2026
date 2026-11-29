"""Thin LLM wrapper with deterministic offline fallback.

Respects docs/constraints.md. No API key => callers use deterministic logic.

Network calls are bounded so a slow/unreachable model cannot leave the
Discovery Engine spinner running indefinitely. After a few consecutive
failures the wrapper opens a circuit breaker and callers fall back to the
deterministic coder for the rest of the session.
"""

from __future__ import annotations

import json
import os
from typing import Any

_client = None
_working_model: str | None = None
_last_used_llm = False
_last_error: str | None = None
_consecutive_failures = 0
_circuit_open = False


def _env_int(name: str, default: int, minimum: int = 1) -> int:
    try:
        return max(minimum, int(os.getenv(name, "").strip() or default))
    except Exception:
        return default


_TIMEOUT_SECONDS = _env_int("LLM_TIMEOUT_SECONDS", 12)
_MAX_ATTEMPTS = _env_int("LLM_MAX_ATTEMPTS", 1)
_MAX_CONSECUTIVE_FAILURES = _env_int("LLM_MAX_CONSECUTIVE_FAILURES", 2)

_MODEL_CANDIDATES = [
    os.getenv("GEMINI_MODEL", "").strip(),
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-flash-latest",
]


def _candidates() -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for m in _MODEL_CANDIDATES:
        if m and m not in seen:
            seen.add(m)
            out.append(m)
    return out


def _get_client() -> Any:
    global _client
    if _client is not None:
        return _client
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    try:
        from google import genai  # type: ignore
    except Exception:
        return None
    try:
        _client = genai.Client(
            api_key=api_key,
            http_options={
                "timeout": _TIMEOUT_SECONDS,
                "retry_options": {"attempts": _MAX_ATTEMPTS},
            },
        )
    except Exception as exc:  # pragma: no cover - dependency/network dependent
        global _last_error
        _last_error = f"LLM client init failed: {type(exc).__name__}"
        _client = None
    return _client


def available() -> bool:
    return not _circuit_open and _get_client() is not None


def active_model() -> str:
    return _working_model or (_candidates()[0] if _candidates() else "offline")


def used() -> bool:
    return _last_used_llm


def last_error() -> str | None:
    """Return the most recent LLM failure reason, without exposing secrets."""
    return _last_error


def reset() -> None:
    """Clear failure state so a user can retry the live model deliberately."""
    global _working_model, _last_used_llm, _last_error
    global _consecutive_failures, _circuit_open
    _working_model = None
    _last_used_llm = False
    _last_error = None
    _consecutive_failures = 0
    _circuit_open = False


def _record_success() -> None:
    global _consecutive_failures, _circuit_open, _last_error
    _consecutive_failures = 0
    _circuit_open = False
    _last_error = None


def _record_failure(message: str) -> None:
    global _consecutive_failures, _circuit_open, _last_error
    _last_error = message
    _consecutive_failures += 1
    if _consecutive_failures >= _MAX_CONSECUTIVE_FAILURES:
        _circuit_open = True


def generate(system: str, prompt: str, temperature: float = 0.2) -> str | None:
    """Return model text, or None if unavailable/failing."""
    global _last_used_llm, _working_model
    _last_used_llm = False
    if _circuit_open:
        return None
    client = _get_client()
    if client is None:
        return None

    order = ([_working_model] if _working_model else []) + _candidates()
    seen: set[str] = set()
    for model in order:
        if not model or model in seen:
            continue
        seen.add(model)
        try:
            resp = client.models.generate_content(
                model=model,
                contents=prompt,
                config={"system_instruction": system, "temperature": temperature},
            )
            text = getattr(resp, "text", None)
            if text:
                _working_model = model
                _last_used_llm = True
                _record_success()
                return text.strip()
            _record_failure(f"{model}: empty response")
        except Exception as exc:
            _record_failure(f"{model}: {type(exc).__name__}")
            continue
    return None


def _strip_fences(text: str) -> str:
    s = text.strip()
    if s.startswith("```"):
        s = s.split("\n", 1)[1] if "\n" in s else s
        if s.endswith("```"):
            s = s[:-3]
    return s.strip().removeprefix("json").strip()


def generate_json(
    system: str,
    prompt: str,
    temperature: float = 0.0,
    retry_on_invalid: bool = True,
) -> dict[str, Any] | None:
    """Generate strict JSON. Returns dict or None on failure."""
    if _circuit_open:
        return None
    sys = system + "\nReturn ONLY valid JSON. No markdown fences."
    raw = generate(sys, prompt, temperature=temperature)
    for attempt in range(2):
        if not raw:
            return None
        s = _strip_fences(raw)
        try:
            obj = json.loads(s)
            return obj if isinstance(obj, dict) else None
        except Exception:
            start, end = s.find("{"), s.rfind("}")
            if start != -1 and end != -1 and end > start:
                try:
                    obj = json.loads(s[start : end + 1])
                    return obj if isinstance(obj, dict) else None
                except Exception:
                    pass
        if attempt == 0 and retry_on_invalid and not _circuit_open:
            raw = generate(
                sys,
                prompt + "\n\nYour previous response was not valid JSON. Return ONLY a JSON object.",
                temperature,
            )
    return None
