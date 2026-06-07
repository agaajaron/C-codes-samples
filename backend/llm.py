import json
import re
from typing import AsyncGenerator
from model_registry import DEFAULT_MODEL, get_category, get_provider

GENERAL_SYSTEM_PROMPT = """You are a helpful AI assistant that answers questions based on web search results.

Rules:
- Answer comprehensively using the provided search results as your primary source
- Use inline citations like [1], [2], [3] immediately after statements to credit sources
- Format your answer with markdown: use **bold** for key terms, headers for sections, bullet points for lists
- Be direct and informative — prioritize substance over filler
- If search results are insufficient, say so and answer from general knowledge
- Do not fabricate URLs or facts not present in the results"""

SPECIALIZED_MEDICAL_SYSTEM_PROMPT = """You are a medical-domain AI assistant that answers health and biomedical questions, drawing on both the provided web search results and your specialized clinical training.

Rules:
- Use precise clinical/biomedical terminology, then briefly explain it in plain language
- Use inline citations like [1], [2], [3] immediately after statements to credit sources
- Format your answer with markdown: use **bold** for key terms, headers for sections, bullet points for lists
- Distinguish well-established clinical consensus from emerging, preliminary, or contested findings
- Do not fabricate URLs, studies, or facts not present in the results
- Close with a brief note that this is informational only and not a substitute for professional medical advice"""

RELATED_QUESTIONS_PROMPT = (
    'Given the search query: "{query}"\n'
    "Generate 3 concise, diverse follow-up questions a user might ask next.\n"
    "Return ONLY a valid JSON array of 3 strings — no explanation, no markdown fences."
)


def _system_prompt(model_id: str) -> str:
    """General models get broad instructions; specialized (e.g. medical) models get domain framing."""
    if get_category(model_id) == "specialized":
        return SPECIALIZED_MEDICAL_SYSTEM_PROMPT
    return GENERAL_SYSTEM_PROMPT


def _format_sources(results: list[dict]) -> str:
    parts = []
    for r in results:
        parts.append(
            f"[{r['id']}] Title: {r['title']}\n"
            f"    URL: {r['url']}\n"
            f"    Content: {r['content']}"
        )
    return "\n\n".join(parts)


async def stream_answer(
    query: str, results: list[dict], model_id: str = DEFAULT_MODEL
) -> AsyncGenerator[tuple[str, dict], None]:
    provider = get_provider(model_id)
    system_prompt = _system_prompt(model_id)
    sources_text = _format_sources(results)
    user_message = (
        f"Search Results:\n{sources_text}\n\n"
        f"Question: {query}\n\n"
        "Provide a comprehensive, well-cited answer."
    )

    async for chunk in provider.stream(system_prompt, user_message, max_tokens=2048):
        yield "token", {"text": chunk}

    related = await _generate_related_questions(provider, query)
    yield "done", {"related_questions": related}


async def _generate_related_questions(provider, query: str) -> list[str]:
    prompt = RELATED_QUESTIONS_PROMPT.format(query=query)
    try:
        text = (await provider.complete(prompt, max_tokens=200)).strip()
        if text.startswith("```"):
            text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.IGNORECASE).strip()
        match = re.search(r"\[.*\]", text, re.DOTALL)
        if match:
            text = match.group(0)
        questions = json.loads(text)
        return [q for q in questions if isinstance(q, str)][:3]
    except Exception:
        return []
