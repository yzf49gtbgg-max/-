# PROJECT ?¿

An experimental autonomous AI cognitive architecture.

> The system models identity, memory, goals, attention, reflection, and bounded hybrid autonomy. These mechanisms do not establish or claim phenomenal consciousness.

## Current status

**Foundation v0.1** — first executable cognitive core.

Included:
- Persistent SQLite memory for notes, events, and goals
- Self-model with no preselected personal identity
- Event-driven processing and explicit cognitive cycles
- Hybrid autonomy through bounded, manually invoked cycles
- Goal proposals requiring approval before execution
- Tests for memory and core behavior

Not included yet: an LLM provider, always-on service, public user access, 3D world, or a claim of real consciousness.

## Quick start

Requires Python 3.11+.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python -m ego
pytest
```

The default database is `.ego/ego.sqlite3`. Set `EGO_DATA_DIR` to choose another location.

## Safety and privacy

- Never commit API keys, private memories, database files, or personal data.
- This public repository contains source code only.
- Private and public deployments must use separate databases, data directories, credentials, and access controls.
- Autonomy is bounded: this version records observations and proposes goals, but cannot access accounts, contact people, execute arbitrary commands, or modify its own code.

## Principles

1. Identity is not pre-filled; fields may remain undecided.
2. Memory is persistent and inspectable.
3. Goals are proposals until approved by a trusted operator.
4. Every autonomous cycle has resource and action boundaries.
5. Language models are replaceable adapters, not the source of identity or memory.
