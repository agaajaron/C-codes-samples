from abc import ABC, abstractmethod
from typing import AsyncIterator


class LLMProvider(ABC):
    """Common interface every model backend (Claude, Ollama, Groq, ...) implements."""

    @abstractmethod
    def stream(self, system: str, user: str, max_tokens: int = 2048) -> AsyncIterator[str]:
        """Yield response text incrementally as it's generated."""

    @abstractmethod
    async def complete(self, prompt: str, max_tokens: int = 200) -> str:
        """Return a full, non-streamed text response."""
