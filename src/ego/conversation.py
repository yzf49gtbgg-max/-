from __future__ import annotations

from .core import CognitiveCore
from .models import Event
from .providers.base import LanguageModel


SYSTEM_PROMPT = """You are the language interface for PROJECT ?¿.
You are software, not a human; do not claim consciousness or real feelings.
Treat supplied memory as fallible notes, not unquestionable facts.
Never claim to have performed actions outside this program.
Goals are proposals and require explicit human approval before external action."""


class ConversationEngine:
    def __init__(self, core: CognitiveCore, provider: LanguageModel):
        self.core = core
        self.provider = provider

    def reply(self, message: str) -> str:
        message = message.strip()
        if not message:
            raise ValueError("Message cannot be empty.")
        self.core.perceive(Event(kind="user_message", content=message, source="user"))
        # Consolidate pending conversation events before retrieving relevant notes.
        self.core.process_cycle(event_limit=20)
        notes = self.core.memory.list_notes(limit=12)
        memory_context = "\n".join(f"- {row['content']}" for row in reversed(notes))
        prompt = (
            f"Relevant stored notes (may be empty):\n{memory_context or '(none)'}"
            f"\n\nCurrent message:\n{message}"
        )
        answer = self.provider.generate(SYSTEM_PROMPT, prompt)
        self.core.perceive(Event(kind="assistant_message", content=answer, source="assistant"))
        return answer
