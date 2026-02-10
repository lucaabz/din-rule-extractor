from .llm_base import LLMClient


def create_llm_client(backend: str = "ollama", model: str | None = None) -> LLMClient:
    """
    Factory function to create an LLM client.

    Args:
        backend: LLM backend to use ("ollama" or "openai").
        model: Model name to use. Defaults depend on backend:
               - ollama: "llama3.2"
               - openai: "gpt-5-mini"

    Returns:
        LLM client instance.
    """
    if backend == "ollama":
        from .llm_ollama import OllamaClient
        return OllamaClient(model=model or "llama3.2")

    elif backend == "openai":
        from .llm_openai import OpenAIClient
        return OpenAIClient(model=model or "gpt-5-mini")

    else:
        raise ValueError(f"Unsupported backend: {backend}. Use 'ollama' or 'openai'.")
