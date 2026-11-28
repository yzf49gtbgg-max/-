from pathlib import Path

import pytest

from ego.config import Settings
from ego.conversation import ConversationEngine
from ego.core import CognitiveCore
from ego.memory import MemoryStore
from ego.providers.mock import MockLanguageModel


def test_private_and_public_databases_are_separate(tmp_path: Path):
    private = Settings(deployment="private", data_root=tmp_path)
    public = Settings(deployment="public", data_root=tmp_path)
    assert private.database_path != public.database_path
    private_store = MemoryStore(private.database_path)
    public_store = MemoryStore(public.database_path)
    private_store.set_self_field("private_marker", "private-only")
    assert "private_marker" not in public_store.get_self_model()


def test_conversation_records_user_and_assistant_events(tmp_path: Path):
    core = CognitiveCore(MemoryStore(tmp_path / "chat.sqlite3"))
    answer = ConversationEngine(core, MockLanguageModel()).reply("Hello EGO")
    assert answer.startswith("Mock response:")
    events = core.memory.recent_events()
    assert {event["kind"] for event in events} == {"user_message", "assistant_message"}


def test_conversation_rejects_empty_message(tmp_path: Path):
    engine = ConversationEngine(
        CognitiveCore(MemoryStore(tmp_path / "empty.sqlite3")), MockLanguageModel()
    )
    with pytest.raises(ValueError):
        engine.reply("   ")
