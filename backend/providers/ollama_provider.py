import os
import json
import httpx
from .base import LLMProvider


class OllamaProvider(LLMProvider):
    """Runs models locally through Ollama — general (Llama) or specialized (Meditron, BioMistral)."""

    def __init__(self, model: str):
        self.model = model
        self.base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")

    def _unavailable_message(self, detail: str) -> str:
        return (
            f"\n\n> **`{self.model}` is unavailable.** {detail}\n"
            f">\n"
            f"> Install [Ollama](https://ollama.com), make sure it's running, and pull the model:\n"
            f"> ```\n> ollama pull {self.model}\n> ```"
        )

    async def stream(self, system, user, max_tokens=2048):
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "stream": True,
            "options": {"num_predict": max_tokens},
        }
        try:
            async with httpx.AsyncClient(timeout=600.0) as client:
                async with client.stream("POST", f"{self.base_url}/api/chat", json=payload) as response:
                    if response.status_code == 404:
                        yield self._unavailable_message(f"Model not found at {self.base_url}.")
                        return
                    response.raise_for_status()
                    async for line in response.aiter_lines():
                        if not line.strip():
                            continue
                        chunk = json.loads(line)
                        content = chunk.get("message", {}).get("content", "")
                        if content:
                            yield content
        except httpx.ConnectError:
            yield self._unavailable_message(f"Could not connect to Ollama at {self.base_url}.")
        except httpx.HTTPStatusError as e:
            yield self._unavailable_message(f"Ollama returned HTTP {e.response.status_code}.")

    async def complete(self, prompt, max_tokens=200):
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": {"num_predict": max_tokens},
        }
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(f"{self.base_url}/api/chat", json=payload)
            response.raise_for_status()
            return response.json().get("message", {}).get("content", "")
