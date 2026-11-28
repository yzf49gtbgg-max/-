from ego.attention import Attention
from ego.identity import IDENTITY_FIELDS, IdentityModel
from ego.memory import MemoryStore
from ego.models import Event

def test_identity_fields_are_not_preselected(tmp_path):
    identity = IdentityModel(MemoryStore(tmp_path / "identity.sqlite3"))
    assert identity.get() == {}
    identity.leave_undecided("name")
    assert identity.get()["name"] is None
    assert "name" in IDENTITY_FIELDS

def test_urgent_events_rank_higher():
    attention = Attention()
    normal = Event(kind="observation", content="normal")
    urgent = Event(kind="observation", content="urgent", metadata={"urgent": True})
    ranked = attention.rank([normal, urgent])
    assert ranked[0].event_id == urgent.id
