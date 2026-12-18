"""Unified LLM client prioritizing Hugging Face Inference API with Groq/Gemini fallback."""

from __future__ import annotations

import json
import re
import time
from typing import Any

import requests
from huggingface_hub import InferenceClient

from src.config import (
    GEMINI_API_KEY,
    GEMINI_LLM_MODEL,
    GROQ_API_KEY,
    GROQ_LLM_MODEL,
    HF_LLM_MODEL,
    HF_TOKEN,
)


class LLMClientError(RuntimeError):
    """Raised when all configured LLM providers fail."""


def extract_json_object(raw_text: str) -> dict[str, Any]:
    """Safely extract the first valid JSON object from an LLM response."""
    text = (raw_text or "").strip()
    # Strip markdown code fences if present
    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.DOTALL)
    if fence_match:
        text = fence_match.group(1).strip()

    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    # Fallback: locate outermost braces
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        candidate = text[start : end + 1]
        parsed = json.loads(candidate)
        if isinstance(parsed, dict):
            return parsed

    raise ValueError(f"Could not parse JSON object from LLM response: {raw_text[:300]}")


class UnifiedLLMClient:
    """Calls Hugging Face Inference API first, falling back to Groq or Gemini if configured."""

    def __init__(
        self,
        hf_token: str = HF_TOKEN,
        groq_api_key: str = GROQ_API_KEY,
        gemini_api_key: str = GEMINI_API_KEY,
        hf_model: str = HF_LLM_MODEL,
        groq_model: str = GROQ_LLM_MODEL,
        gemini_model: str = GEMINI_LLM_MODEL,
        timeout_sec: int = 60,
        max_retries: int = 3,
    ) -> None:
        self.hf_token = hf_token
        self.groq_api_key = groq_api_key
        self.gemini_api_key = gemini_api_key
        self.hf_model = hf_model
        self.groq_model = groq_model
        self.gemini_model = gemini_model
        self.timeout_sec = timeout_sec
        self.max_retries = max_retries
        self.last_provider_used: str = "none"
        self._disabled_providers: set[str] = set()

        self._hf_client = (
            InferenceClient(api_key=self.hf_token, timeout=self.timeout_sec)
            if self.hf_token
            else None
        )

    def available_providers(self) -> list[str]:
        providers: list[str] = []
        if self.hf_token:
            providers.append(f"HuggingFace ({self.hf_model})")
        if self.groq_api_key:
            providers.append(f"Groq ({self.groq_model})")
        if self.gemini_api_key:
            providers.append(f"Gemini ({self.gemini_model})")
        return providers

    def _call_hf(self, system_prompt: str, user_prompt: str, temperature: float) -> str:
        if not self._hf_client:
            raise RuntimeError("HF_TOKEN tidak dikonfigurasi.")
        response = self._hf_client.chat_completion(
            model=self.hf_model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
            max_tokens=512,
        )
        return response.choices[0].message.content or ""

    def _call_groq(self, system_prompt: str, user_prompt: str, temperature: float) -> str:
        if not self.groq_api_key:
            raise RuntimeError("GROQ_API_KEY tidak dikonfigurasi.")
        resp = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {self.groq_api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": self.groq_model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": temperature,
                "response_format": {"type": "json_object"},
                "max_tokens": 512,
            },
            timeout=self.timeout_sec,
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]

    def _call_gemini(self, system_prompt: str, user_prompt: str, temperature: float) -> str:
        if not self.gemini_api_key:
            raise RuntimeError("GEMINI_API_KEY tidak dikonfigurasi.")
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.gemini_model}:generateContent"
        )
        resp = requests.post(
            url,
            params={"key": self.gemini_api_key},
            headers={"Content-Type": "application/json"},
            json={
                "system_instruction": {"parts": [{"text": system_prompt}]},
                "contents": [{"parts": [{"text": user_prompt}]}],
                "generationConfig": {
                    "temperature": temperature,
                    "responseMimeType": "application/json",
                },
            },
            timeout=self.timeout_sec,
        )
        if not resp.ok:
            raise RuntimeError(f"Gemini HTTP {resp.status_code}: {resp.text[:200]}")
        data = resp.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]

    def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.0,
    ) -> dict[str, Any]:
        """Generate and parse a JSON dict using HF -> Groq -> Gemini fallback chain."""
        chain: list[tuple[str, Any]] = []
        if self.hf_token:
            chain.append((f"HuggingFace:{self.hf_model}", self._call_hf))
        if self.groq_api_key:
            chain.append((f"Groq:{self.groq_model}", self._call_groq))
        if self.gemini_api_key:
            chain.append((f"Gemini:{self.gemini_model}", self._call_gemini))

        if not chain:
            raise LLMClientError(
                "Tidak ada API Key LLM yang aktif. Isi minimal salah satu dari "
                "HF_TOKEN, GROQ_API_KEY, atau GEMINI_API_KEY di file .env."
            )

        errors: list[str] = []
        for provider_name, fn in chain:
            if provider_name in self._disabled_providers:
                continue
            for attempt in range(self.max_retries + 1):
                try:
                    raw = fn(system_prompt, user_prompt, temperature)
                    parsed = extract_json_object(raw)
                    self.last_provider_used = provider_name
                    return parsed
                except Exception as exc:  # noqa: BLE001
                    err_str = str(exc)
                    errors.append(f"{provider_name} (attempt {attempt + 1}): {err_str}")
                    # Fast-fail non-retryable provider errors (credit limit / unsupported model)
                    lower = err_str.lower()
                    if any(
                        token in lower
                        for token in (
                            "pre-paid credits",
                            "model_not_supported",
                            "is not supported by any provider",
                            "http 402",
                            "http 404",
                        )
                    ):
                        self._disabled_providers.add(provider_name)
                        break
                    if attempt < self.max_retries:
                        if "http 429" in lower or "quota" in lower or "rate limit" in lower:
                            time.sleep(20.0 * (attempt + 1))
                        else:
                            time.sleep(1.5 * (attempt + 1))

        raise LLMClientError("Semua provider LLM gagal:\n" + "\n".join(errors))
