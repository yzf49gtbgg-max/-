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


## Mobile-friendly web interface

Start locally with `ego serve` and open `http://127.0.0.1:8765` in a browser on the same device. The interface supports conversation when a model is configured, observations, goal proposals, and viewing memory and identity.

For a remote host, bind explicitly and set a long random token in the host environment:

```bash
EGO_WEB_TOKEN=<long-random-secret> ego serve --host 0.0.0.0 --port 8765
```

Enter that token in the web page. Expose the server only behind HTTPS at the hosting proxy and keep the token private. PRIVATE and PUBLIC continue to use separate database paths. This server is not an iOS app and is not hosted by this repository.


## Deploy a temporary mobile demo on Render

1. Open the Render Dashboard and sign in.
2. Choose **New → Blueprint**.
3. Connect the GitHub repository `yzf49gtbgg-max/-` and select branch `main`.
4. Review the service described by `render.yaml`, then choose **Deploy Blueprint**.
5. After deployment, open the service's Environment page and reveal the generated `EGO_WEB_TOKEN`. Copy it privately.
6. Open the generated `onrender.com` URL on the iPhone and enter that token in the access field.

**Important data warning:** Render's free web service has an ephemeral filesystem. Its local SQLite database can be lost when the service sleeps, restarts, or redeploys. Use this deployment only to test the interface. Do not put important private memories into it. A persistent database integration is required before treating this as the permanent PRIVATE instance. Free services also sleep after 15 minutes without incoming traffic and may take about a minute to wake.
