"""LLM layer with three providers.

LLM_PROVIDER=offline (default)  -> no API call; the agent uses rules and templates
LLM_PROVIDER=openai              -> OPENAI_API_KEY, model OPENAI_MODEL (default gpt-4o-mini)
LLM_PROVIDER=anthropic           -> ANTHROPIC_API_KEY, model ANTHROPIC_MODEL
All providers return parsed JSON, so the rest of the agent does not depend on the vendor.
"""
import json
import os

import httpx


class LLM:
    def __init__(self, provider=None):
        self.provider = (provider or os.getenv("LLM_PROVIDER", "offline")).lower()

    @property
    def online(self):
        return self.provider in ("openai", "anthropic")

    def json(self, system: str, user: str) -> dict:
        if self.provider == "openai":
            r = httpx.post("https://api.openai.com/v1/chat/completions", timeout=60,
                           headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
                           json={"model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"), "temperature": 0,
                                 "response_format": {"type": "json_object"},
                                 "messages": [{"role": "system", "content": system},
                                              {"role": "user", "content": user}]})
            r.raise_for_status()
            return json.loads(r.json()["choices"][0]["message"]["content"])
        if self.provider == "anthropic":
            r = httpx.post("https://api.anthropic.com/v1/messages", timeout=60,
                           headers={"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01"},
                           json={"model": os.environ["ANTHROPIC_MODEL"], "max_tokens": 1024, "temperature": 0,
                                 "system": system + "\nAnswer with one JSON object only.",
                                 "messages": [{"role": "user", "content": user}]})
            r.raise_for_status()
            text = r.json()["content"][0]["text"]
            return json.loads(text[text.find("{"): text.rfind("}") + 1])
        raise RuntimeError("offline provider has no LLM – use the rule-based path")
