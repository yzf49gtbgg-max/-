from .autonomy import HybridAutonomy
from .core import CognitiveCore
from .models import Event


def main() -> None:
    core = CognitiveCore()
    autonomy = HybridAutonomy(core)
    autonomy.on_event(Event(
        kind="observation",
        content="The cognitive foundation has started.",
        source="system",
    ))
    report = autonomy.run_cycle()
    print("PROJECT ?¿ — Cognitive Foundation v0.1")
    print(report.summary)
    print("Self-model:", core.self_model() or "(identity fields are undecided)")


if __name__ == "__main__":
    main()
