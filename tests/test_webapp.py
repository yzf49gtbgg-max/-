from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import json
import threading
from http.server import ThreadingHTTPServer

import pytest

from ego.core import CognitiveCore
from ego.memory import MemoryStore
from ego.providers.mock import MockLanguageModel
from ego.webapp import EgoService, make_handler, serve


def test_service_persists_observations_goals_and_identity(tmp_path: Path):
    service = EgoService(CognitiveCore(MemoryStore(tmp_path / "web.sqlite3")), MockLanguageModel())
    service.add_event("A web observation")
    goal = service.propose_goal("Study memory", "Improve retention")
    service.set_identity("name", "Undecided")
    state = service.state()
    assert state["events"][0]["content"] == "A web observation"
    assert state["goals"][0]["id"] == goal["id"]
    assert state["identity"]["name"] == "Undecided"
    cycle = service.run_cycle()
    assert cycle["events_processed"] == 1
    assert cycle["notes_created"] == 1


def test_web_api_requires_token(tmp_path: Path):
    service = EgoService(CognitiveCore(MemoryStore(tmp_path / "api.sqlite3")), MockLanguageModel())
    server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(service, "secret"))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        with pytest.raises(HTTPError) as error:
            urlopen(base + "/api/state")
        assert error.value.code == 401
        health = urlopen(base + "/healthz")
        assert health.status == 200
        request = Request(base + "/api/state", headers={"Authorization": "Bearer secret"})
        with urlopen(request) as response:
            assert response.status == 200
            assert json.loads(response.read())["deployment"] == "private"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def test_identity_rejects_unknown_fields(tmp_path: Path):
    service = EgoService(CognitiveCore(MemoryStore(tmp_path / "identity.sqlite3")))
    with pytest.raises(ValueError):
        service.set_identity("password", "not allowed")


def test_remote_server_rejects_short_token(monkeypatch, tmp_path: Path):
    monkeypatch.setenv("EGO_WEB_TOKEN", "too-short")
    monkeypatch.setenv("EGO_DATA_ROOT", str(tmp_path))
    with pytest.raises(RuntimeError, match="at least 32 characters"):
        serve("0.0.0.0", 0)
