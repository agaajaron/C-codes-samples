import os
import json
from typing import AsyncGenerator
import anthropic
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = """You are a helpful AI assistant that answers questions based on web search results.

Rules:
- Answer comprehensively using the provided search results as your primary source
- Use inline citations like [1], [2], [3] immediately after statements to credit sources
- Format your answer with markdown: use **bold** for key terms, headers for sections, bullet points for lists
- Be direct and informative — prioritize substance over filler
- If search results are insufficient, say so and answer from general knowledge
- Do not fabricate URLs or facts not present in the results"""


def _format_sources(results: list[dict]) -> str:
    parts = []
    for r in results:
        parts.append(
            f"[{r['id']}] Title: {r['title']}\n"
            f"    URL: {r['url']}\n"
            f"    Content: {r['content']}"
        )
    return "\n\n".join(parts)


async def stream_answer(query: str, results: list[dict]) -> AsyncGenerator[tuple[str, dict], None]:
    sources_text = _format_sources(results)
    user_message = (
        f"Search Results:\n{sources_text}\n\n"
        f"Question: {query}\n\n"
        "Provide a comprehensive, well-cited answer."
    )

    with client.messages.stream(
        model="claude-opus-4-8",
        max_tokens=2048,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    ) as stream:
        for text in stream.text_stream:
            yield "token", {"text": text}

    related = await _generate_related_questions(query)
    yield "done", {"related_questions": related}


async def _generate_related_questions(query: str) -> list[str]:
    try:
        response = client.messages.create(
            model="claude-opus-4-8",
            max_tokens=200,
            messages=[
                {
                    "role": "user",
                    "content": (
                        f"Given the search query: \"{query}\"\n"
                        "Generate 3 concise, diverse follow-up questions a user might ask next.\n"
                        "Return ONLY a valid JSON array of 3 strings. No explanation, no markdown."
                    ),
                }
            ],
        )
        return json.loads(response.content[0].text)
    except Exception:
        return []
