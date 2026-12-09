"""Rewrite follow-up questions using the bounded conversation history."""
from __future__ import annotations
import os
from openai import OpenAI


def rewrite_query(question, history=None):
    original = (question or "").strip()
    if not original or not history:
        return original
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        return original
    recent = [{"role": str(x.get("role", "user")), "content": str(x.get("content", ""))[:1000]}
              for x in history[-6:] if isinstance(x, dict)]
    model = os.getenv("OPENROUTER_MODEL", "openrouter/deepseek/deepseek-chat")
    if model.startswith("openrouter/"):
        model = model[len("openrouter/"):]
    try:
        client = OpenAI(api_key=api_key, base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"), timeout=15.0, max_retries=0)
        response = client.chat.completions.create(model=model, temperature=0, messages=[
            {"role": "system", "content": "Rewrite the current hotel question as one short standalone search query using the history only to resolve references. Preserve its meaning. Never invent hotel facts. Return only the query."},
            {"role": "user", "content": f"History: {recent}\nCurrent question: {original}"},
        ])
        rewritten = (response.choices[0].message.content or "").strip().strip('"')
        return rewritten if rewritten and len(rewritten) <= 500 else original
    except Exception:
        return original
