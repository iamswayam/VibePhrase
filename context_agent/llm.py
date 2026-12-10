"""The only module that knows which LLM provider is in use.

Everything else depends on the one-method `StructuredLLM` protocol, which keeps
the provider swappable and lets tests use a fake model with no network.
"""

from typing import Protocol, TypeVar

from pydantic import BaseModel

from context_agent.config import Settings

T = TypeVar("T", bound=BaseModel)


class StructuredLLM(Protocol):
    def generate(self, schema: type[T], system: str, user: str) -> T: ...


class GeminiLLM:
    def __init__(self, model: str, temperature: float) -> None:
        # Imported here so the rest of the project works without the SDK installed.
        from langchain_google_genai import ChatGoogleGenerativeAI

        self._chat = ChatGoogleGenerativeAI(model=model, temperature=temperature)

    def generate(self, schema: type[T], system: str, user: str) -> T:
        structured = self._chat.with_structured_output(schema)
        result = structured.invoke([("system", system), ("human", user)])
        if not isinstance(result, schema):
            result = schema.model_validate(result)
        return result


def create_llm(settings: Settings) -> StructuredLLM:
    if settings.provider == "gemini":
        return GeminiLLM(settings.model, settings.temperature)
    raise ValueError(f"Unsupported provider '{settings.provider}'. Implemented: gemini")
