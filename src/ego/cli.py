from __future__ import annotations

import argparse
from dataclasses import asdict
import json

from .autonomy import AutonomyLimits, HybridAutonomy
from .config import Settings
from .conversation import ConversationEngine
from .core import CognitiveCore
from .memory import MemoryStore
from .models import Event
from .identity import IdentityModel
from .webapp import serve
from .providers import OpenAICompatibleLanguageModel


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ego", description="PROJECT ?¿ cognitive system")
    sub = parser.add_subparsers(dest="command", required=True)
    event = sub.add_parser("event", help="store an observation")
    event.add_argument("content")
    event.add_argument("--kind", default="observation")
    for name in ("cycle", "memory", "notes", "goals", "identity"):
        sub.add_parser(name, help=f"inspect or run {name}")
    goal = sub.add_parser("propose-goal", help="save a goal proposal; it is not executed")
    goal.add_argument("title")
    goal.add_argument("rationale")
    identity = sub.add_parser("set-identity", help="set a self-model field")
    identity.add_argument("field")
    identity.add_argument("value")
    chat = sub.add_parser("chat", help="chat through the configured model provider")
    chat.add_argument("message")
    web = sub.add_parser("serve", help="start the mobile-friendly web interface")
    web.add_argument("--host", default="127.0.0.1")
    web.add_argument("--port", type=int, default=8765)
    leave = sub.add_parser("leave-identity-undecided", help="clear an identity field")
    leave.add_argument("field")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    settings = Settings.from_env()
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    store = MemoryStore(settings.database_path)
    core = CognitiveCore(store)

    if args.command == "event":
        core.perceive(Event(kind=args.kind, content=args.content, source="cli"))
        print("Event stored.")
    elif args.command == "cycle":
        limits = AutonomyLimits(settings.max_events_per_cycle, settings.max_cycles_per_session)
        report = HybridAutonomy(core, limits).run_cycle()
        print(json.dumps(asdict(report), ensure_ascii=False, indent=2))
    elif args.command == "memory":
        print(json.dumps({
            "deployment": settings.deployment,
            "database": str(settings.database_path),
            "recent_events": len(store.recent_events(100000)),
            "notes": len(store.list_notes(100000)),
            "goals": len(store.list_goals()),
        }, ensure_ascii=False, indent=2))
    elif args.command == "notes":
        print(json.dumps(store.list_notes(), ensure_ascii=False, indent=2))
    elif args.command == "goals":
        print(json.dumps(store.list_goals(), ensure_ascii=False, indent=2))
    elif args.command == "propose-goal":
        goal = core.propose_goal(args.title, args.rationale)
        print(f"Proposed, not executed: {goal.title} [{goal.id}]")
    elif args.command == "identity":
        print(json.dumps(core.self_model(), ensure_ascii=False, indent=2))
    elif args.command == "set-identity":
        IdentityModel(store).set_field(args.field, args.value)
        print(f"Saved identity field: {args.field}")
    elif args.command == "leave-identity-undecided":
        IdentityModel(store).leave_undecided(args.field)
        print(f"Left identity field undecided: {args.field}")
    elif args.command == "serve":
        serve(args.host, args.port)
    elif args.command == "chat":
        provider = OpenAICompatibleLanguageModel.from_env()
        print(ConversationEngine(core, provider).reply(args.message))


if __name__ == "__main__":
    main()
