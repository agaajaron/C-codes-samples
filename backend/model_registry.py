from providers import AnthropicProvider, GroqProvider, LLMProvider, OllamaProvider

DEFAULT_MODEL = "claude-opus"

# "general" = broad-purpose answer generation; "specialized" = domain-tuned models
# (e.g. medical) that trade general knowledge for depth in one field.
_REGISTRY = {
    "claude-opus": {
        "label": "Claude Opus",
        "category": "general",
        "description": "Anthropic's most capable model — strongest all-round answers.",
        "factory": lambda: AnthropicProvider("claude-opus-4-8"),
    },
    "llama-local": {
        "label": "Llama 3.1 8B (local · Ollama)",
        "category": "general",
        "description": "Runs on your machine via Ollama. Free and private; no API key needed.",
        "factory": lambda: OllamaProvider("llama3.1"),
    },
    "llama-cloud": {
        "label": "Llama 3.3 70B (Groq cloud)",
        "category": "general",
        "description": "Hosted Llama inference via Groq — fast, no local hardware required.",
        "factory": lambda: GroqProvider("llama-3.3-70b-versatile"),
    },
    "meditron-local": {
        "label": "Meditron 7B — medical (local · Ollama)",
        "category": "specialized",
        "description": "Fine-tuned on clinical guidelines and medical literature.",
        "factory": lambda: OllamaProvider("meditron"),
    },
    "biomistral-local": {
        "label": "BioMistral 7B — medical (local · Ollama)",
        "category": "specialized",
        "description": "Mistral fine-tuned on PubMed Central biomedical text.",
        "factory": lambda: OllamaProvider("biomistral"),
    },
}


def list_models() -> list[dict]:
    return [
        {
            "id": model_id,
            "label": cfg["label"],
            "category": cfg["category"],
            "description": cfg["description"],
        }
        for model_id, cfg in _REGISTRY.items()
    ]


def get_provider(model_id: str) -> LLMProvider:
    cfg = _REGISTRY.get(model_id)
    if cfg is None:
        raise ValueError(f"Unknown model id: '{model_id}'")
    return cfg["factory"]()


def get_category(model_id: str) -> str:
    cfg = _REGISTRY.get(model_id)
    return cfg["category"] if cfg else "general"
