# PROJECT ?¿ runbook

## Install and inspect

Requires Python 3.11 or newer.

```bash
python -m pip install -e ".[dev]"
ego --help
pytest
```

## Isolated deployments

The default deployment is PRIVATE. Select the namespace explicitly:

```bash
EGO_DEPLOYMENT=private ego memory
EGO_DEPLOYMENT=public ego memory
```

Databases are stored separately at `.ego/private/ego.sqlite3` and `.ego/public/ego.sqlite3`.
Set `EGO_DATA_ROOT` to move the common parent directory. Do not point either deployment at the other's database.

## Basic cognitive loop

```bash
ego event "A new observation"
ego cycle
ego notes
ego propose-goal "Review an idea" "It may improve the project"
ego goals
ego identity
ego set-identity interests "undecided"
```

A proposed goal is only recorded. This CLI does not execute it.

## Language model connection

The adapter supports OpenAI-compatible `/chat/completions` endpoints. Configure these environment variables in the runtime that launches EGO:

- `EGO_LLM_BASE_URL`: provider API base URL
- `EGO_LLM_MODEL`: model identifier
- `EGO_LLM_API_KEY`: secret key

Then run `ego chat "Hello"`. Never commit secrets or paste them into source files. API use may incur cost; this project does not assume a provider is free. Without these variables, memory and cognitive-cycle commands still work offline.

## Current boundaries

This is a bounded software architecture, not evidence of consciousness. No always-on scheduler, external account access, self-modifying code, public hosted service, 3D avatar, or virtual room is included in this release.
