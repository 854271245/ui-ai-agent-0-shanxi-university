from __future__ import annotations

import httpx

from app.core.config import Settings, get_settings
from app.services.rag import KnowledgeChunk, fallback_answer


def provider_config(settings: Settings) -> tuple[str, str, str]:
    provider = settings.ai_provider.lower()
    if provider == "claude":
        return settings.claude_base_url, settings.claude_api_key, settings.claude_model
    if provider == "gemini":
        return settings.gemini_base_url, settings.gemini_api_key, settings.gemini_model
    return settings.openai_base_url, settings.openai_api_key, settings.openai_model


async def chat_with_rag(message: str, history: list[dict[str, str]], chunks: list[KnowledgeChunk]) -> dict[str, str | list[str]]:
    settings = get_settings()
    base_url, api_key, model = provider_config(settings)
    provider = settings.ai_provider.lower()
    sources = [chunk.source + " / " + chunk.title for chunk in chunks]
    if not api_key:
        return {"answer": fallback_answer(message, chunks), "sources": sources, "provider": "local-rag"}

    context = "\n\n".join(f"[{chunk.title}] {chunk.content}" for chunk in chunks)
    messages = [
        {
            "role": "system",
            "content": (
                "你是山西大学东山校区智慧生活平台 DongshanGPT。"
                "只能基于给定校园知识和常识给出稳妥建议；不确定时明确说明需要以学校官方通知为准。"
            ),
        },
        {"role": "system", "content": f"RAG context:\n{context}"},
        *history[-6:],
        {"role": "user", "content": message},
    ]
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            resp = await client.post(
                base_url.rstrip("/") + "/chat/completions",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json={"model": model, "messages": messages, "temperature": 0.3},
            )
            resp.raise_for_status()
            answer = resp.json()["choices"][0]["message"]["content"]
            return {"answer": answer, "sources": sources, "provider": provider}
    except Exception:
        return {"answer": fallback_answer(message, chunks), "sources": sources, "provider": "local-rag-fallback"}
