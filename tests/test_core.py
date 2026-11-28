from ego.autonomy import AutonomyLimits, HybridAutonomy
from ego.core import CognitiveCore
from ego.memory import MemoryStore
from ego.models import Event


def make_core(tmp_path):
    return CognitiveCore(MemoryStore(tmp_path / "test.sqlite3"))


def test_event_is_persisted_and_processed(tmp_path):
    core = make_core(tmp_path)
    core.perceive(Event(kind="observation", content="A new idea."))
    report = core.process_cycle()
    assert report.events_processed == 1
    assert report.notes_created == 1
    assert "A new idea." in core.memory.list_notes()[0]["content"]


def test_identity_starts_undecided(tmp_path):
    core = make_core(tmp_path)
    assert core.self_model() == {}


def test_goal_is_proposed_not_executed(tmp_path):
    core = make_core(tmp_path)
    goal = core.propose_goal("Explore astronomy", "Curiosity-driven research")
    assert goal.status == "proposed"
    assert core.memory.list_goals("proposed")[0]["title"] == "Explore astronomy"


def test_hybrid_cycle_limit(tmp_path):
    core = make_core(tmp_path)
    autonomy = HybridAutonomy(core, AutonomyLimits(max_cycles_per_session=1))
    autonomy.run_cycle()
    try:
        autonomy.run_cycle()
    except RuntimeError as exc:
        assert "limit" in str(exc)
    else:
        raise AssertionError("Cycle limit was not enforced")
