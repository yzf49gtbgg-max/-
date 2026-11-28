# PROJECT ?¿

An experimental cognitive architecture with persistent memory, a replaceable language-model interface, and bounded hybrid autonomy.

> This software models identity, memory, goals and reflection. It does not establish or claim phenomenal consciousness.

## Implemented foundation

- SQLite persistence for events, notes, goals and a self-model.
- Identity fields start undecided and can be populated without a predefined persona.
- Bounded cognitive cycles and event-driven memory processing.
- Separate PRIVATE and PUBLIC database namespaces.
- CLI for events, cycles, memory inspection, identity and goal proposals.
- Conversation engine with a pluggable OpenAI-compatible chat-completions adapter.
- Mock provider for offline tests.
- GitHub Actions test workflow.

## Quick start

Requires Python 3.11+.

```bash
python -m pip install -e ".[dev]"
ego --help
pytest
```

## Basic use

```bash
ego event "A new observation"
ego cycle
ego notes
ego propose-goal "Explore an idea" "It may be useful"
ego goals
ego identity
```

A goal is only proposed and stored. It is not automatically executed.

## PRIVATE and PUBLIC

The default deployment is PRIVATE. Choose the namespace with `EGO_DEPLOYMENT`:

```bash
EGO_DEPLOYMENT=private ego memory
EGO_DEPLOYMENT=public ego memory
```

The default databases are isolated at `.ego/private/ego.sqlite3` and `.ego/public/ego.sqlite3`. Set `EGO_DATA_ROOT` to change their shared parent directory. Keep credentials and access controls separate as well.

## Mobile web interface

Run `ego serve` and open `http://127.0.0.1:8765`. The responsive interface is Arabic-first and supports chat, observations, goal proposals, cognitive cycles, and inspection of memory and identity. Remote binding requires a strong `EGO_WEB_TOKEN`; put it behind HTTPS. A Streamlit Community Cloud entry point is included in `streamlit_app.py` with dependencies in `requirements.txt`. Deploy by choosing this repository and setting the main file path to `streamlit_app.py`. **The free hosted filesystem is not durable; SQLite memory may be lost after a restart or redeploy. Do not use the demo for important private memories.** The older Render blueprint remains available as an alternative. See [docs/RUNBOOK.md](docs/RUNBOOK.md).

## Connect a language model

The adapter uses an OpenAI-compatible `/chat/completions` endpoint. Set these environment variables in the environment that runs EGO:

- `EGO_LLM_BASE_URL`
- `EGO_LLM_MODEL`
- `EGO_LLM_API_KEY`

Then:

```bash
ego chat "Hello"
```

The API key is read from the environment and is not stored in the repository or memory. A provider may charge for API usage; no paid provider is assumed to be free. Without provider settings, local memory and cognitive-cycle commands still work.

See [docs/RUNBOOK.md](docs/RUNBOOK.md) for operating instructions.

## Not implemented in this foundation

- Always-on hosted service or scheduler.
- Public multi-user website, authentication or account management.
- 3D avatar, voice, or virtual room.
- Autonomous external actions or self-modifying source code.
- Any scientifically validated form of machine consciousness.

The hybrid autonomy layer is deliberately bounded and invoked by a host or operator. This repository is source code, not a deployed mobile app.
