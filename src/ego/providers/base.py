from typing import Protocol

class LanguageModel(Protocol):
    """Provider boundary; implementations do not own identity or memory."""
    def generate(self, system_prompt: str, user_prompt: str) -> str: ...

class NoLanguageModelConfigured(RuntimeError):
    pass
