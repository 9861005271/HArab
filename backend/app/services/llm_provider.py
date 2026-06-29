"""Extension point for the future RAG/LLM-driven structure proposal feature.

Not used in this phase. Once an LLM API key and the reference documents
(guide, regulation, comparable structures) are available, implement
LLMProvider.generate_proposal to retrieve relevant chunks and call the model.
"""
from abc import ABC, abstractmethod


class LLMProvider(ABC):
    @abstractmethod
    def generate_proposal(self, prompt: str, context_chunks: list[str]) -> str:
        raise NotImplementedError


class NotConfiguredLLMProvider(LLMProvider):
    def generate_proposal(self, prompt: str, context_chunks: list[str]) -> str:
        raise NotImplementedError("لم يتم إعداد مزود نموذج اللغة بعد")


def get_llm_provider() -> LLMProvider:
    return NotConfiguredLLMProvider()
