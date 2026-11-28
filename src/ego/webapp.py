from __future__ import annotations

import json
from dataclasses import asdict
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import urlparse

from .autonomy import AutonomyLimits, HybridAutonomy
from .config import Settings
from .conversation import ConversationEngine
from .core import CognitiveCore
from .identity import IdentityModel
from .memory import MemoryStore
from .models import Event
from .providers import NoLanguageModelConfigured, OpenAICompatibleLanguageModel


class EgoService:
    def __init__(self, core: CognitiveCore, provider: Any = None, deployment: str = "private"):
        self.core, self.provider, self.deployment = core, provider, deployment
        self.identity = IdentityModel(core.memory)
        self.autonomy = HybridAutonomy(core, AutonomyLimits())

    def state(self) -> dict[str, Any]:
        return {"deployment": self.deployment, "events": self.core.memory.recent_events(30),
                "notes": self.core.memory.list_notes(30), "goals": self.core.memory.list_goals(),
                "identity": self.identity.get(), "chat_enabled": self.provider is not None}

    def chat(self, message: str) -> str:
        if self.provider is None:
            raise NoLanguageModelConfigured("Configure EGO_LLM_BASE_URL, EGO_LLM_MODEL and EGO_LLM_API_KEY.")
        return ConversationEngine(self.core, self.provider).reply(message)

    def add_event(self, content: str) -> None:
        self.core.perceive(Event(kind="observation", content=content, source="web"))

    def propose_goal(self, title: str, rationale: str) -> dict[str, str]:
        goal = self.core.propose_goal(title, rationale)
        return {"id": goal.id, "title": goal.title, "status": goal.status}

    def set_identity(self, field: str, value: str) -> None:
        self.identity.set_field(field, value)

    def run_cycle(self) -> dict[str, Any]:
        return asdict(self.autonomy.run_cycle())


PAGE = r"""<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#111318"><title>PROJECT ?¿</title>
<style>
:root{color-scheme:dark;font-family:system-ui;background:#111318;color:#edf0f5}
*{box-sizing:border-box}body{margin:0}header{padding:18px 16px;border-bottom:1px solid #30343d;position:sticky;top:0;background:#111318}
h1{font-size:20px;margin:0}.muted,small{color:#a6adba}.wrap{max-width:760px;margin:auto;padding:16px}
.panel{background:#1b1f27;border:1px solid #30343d;border-radius:14px;padding:14px;margin:12px 0}
input,textarea,button{font:inherit;border-radius:10px;border:1px solid #414855;padding:12px;background:#11151b;color:#edf0f5;width:100%}
textarea{min-height:76px;resize:vertical}button{background:#d9e2f2;color:#151923;font-weight:700;border:0;cursor:pointer;margin-top:8px}
#messages{display:flex;flex-direction:column;gap:9px;max-height:45vh;overflow:auto}
.msg{padding:11px;border-radius:12px;background:#252b35;white-space:pre-wrap;overflow-wrap:anywhere}.user{background:#303d51}
h2{font-size:15px;margin:0 0 10px}pre{white-space:pre-wrap;overflow-wrap:anywhere;color:#c6cfdd;font-size:12px}
#status{min-height:20px;color:#b9c7dc;font-size:13px}
</style></head><body><header><div class="wrap" style="padding:0"><h1>PROJECT ?¿</h1><small id="meta">Loading</small></div></header>
<main class="wrap">
<section class="panel"><h2>رمز الاتصال</h2><input id="token" type="password" autocomplete="off" placeholder="رمز الوصول للخادم البعيد إن طُلب"><p class="muted">يبقى الرمز في الصفحة ولا يتم حفظه.</p></section>
<section class="panel"><h2>المحادثة</h2><div id="messages"></div><textarea id="message" placeholder="اكتب رسالة..."></textarea><button id="send">إرسال</button><p id="status"></p></section>
<section class="panel"><h2>ملاحظة جديدة</h2><textarea id="event" placeholder="اكتب ملاحظة لحفظها"></textarea><button id="saveEvent">حفظ الملاحظة</button></section>
<section class="panel"><h2>اقتراح هدف</h2><input id="goalTitle" placeholder="عنوان الهدف"><textarea id="goalWhy" placeholder="لماذا قد يكون هذا الهدف مهمًا؟"></textarea><button id="saveGoal">حفظ الاقتراح</button><p class="muted">تُحفظ الاقتراحات فقط ولا تُنفذ تلقائيًا.</p></section>
<section class="panel"><h2>الدورة المعرفية</h2><button id="cycle">تشغيل دورة معرفية</button></section>
<section class="panel"><h2>الذاكرة والهوية</h2><button id="refresh">تحديث البيانات</button><pre id="state">جارٍ التحميل…</pre></section>
</main>
<script>
const $=id=>document.getElementById(id), headers=()=>({'Content-Type':'application/json','Authorization':'Bearer '+$('token').value});
async function api(path,body){const r=await fetch(path,{method:body?'POST':'GET',headers:headers(),body:body?JSON.stringify(body):undefined});const d=await r.json();if(!r.ok)throw Error(d.error||('HTTP '+r.status));return d}
function message(role,text){const n=document.createElement('div');n.className='msg '+(role==='You'?'user':'');n.textContent=(role==='You'?'أنت':role)+': '+text;$('messages').appendChild(n);$('messages').scrollTop=$('messages').scrollHeight}
async function refresh(){try{const s=await api('/api/state');$('meta').textContent=s.deployment.toUpperCase()+' · '+(s.chat_enabled?'النموذج متصل':'وضع الذاكرة · لم يتم إعداد نموذج لغوي');$('state').textContent=JSON.stringify({identity:s.identity,goals:s.goals,notes:s.notes,events:s.events},null,2)}catch(e){$('status').textContent=e.message}}
$('send').onclick=async()=>{const m=$('message').value.trim();if(!m)return;message('You',m);$('message').value='';try{const r=await api('/api/chat',{message:m});message('EGO',r.reply);$('status').textContent=''}catch(e){$('status').textContent=e.message}};
$('saveEvent').onclick=async()=>{try{await api('/api/event',{content:$('event').value});$('event').value='';$('status').textContent='تم حفظ الملاحظة';await refresh()}catch(e){$('status').textContent=e.message}};
$('saveGoal').onclick=async()=>{try{const r=await api('/api/goals',{title:$('goalTitle').value,rationale:$('goalWhy').value});$('status').textContent='تم حفظ الاقتراح: '+r.title;$('goalTitle').value='';$('goalWhy').value='';await refresh()}catch(e){$('status').textContent=e.message}};
$('cycle').onclick=async()=>{try{const r=await api('/api/cycle',{});$('status').textContent=r.summary;await refresh()}catch(e){$('status').textContent=e.message}};
$('refresh').onclick=refresh;refresh();
</script></body></html>"""


def make_handler(service: EgoService, token: str | None):
    class Handler(BaseHTTPRequestHandler):
        server_version = "EGOWeb/0.1"

        def _json(self, status: int, payload: dict[str, Any]) -> None:
            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def _authorized(self) -> bool:
            return token is None or self.headers.get("Authorization", "") == f"Bearer {token}"

        def _body(self) -> dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 1 or length > 65536:
                raise ValueError("Request body must be between 1 and 65536 bytes.")
            value = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(value, dict):
                raise ValueError("JSON body must be an object.")
            return value

        def do_GET(self):
            path = urlparse(self.path).path
            if path == "/healthz":
                self._json(200, {"status": "ok"})
                return
            if path == "/":
                data = PAGE.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
                self.send_header("Referrer-Policy", "no-referrer")
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(data)
                return
            if path.startswith("/api/") and not self._authorized():
                self._json(401, {"error": "Unauthorized"})
            elif path == "/api/state":
                self._json(200, service.state())
            else:
                self._json(404, {"error": "Not found"})

        def do_POST(self):
            if not self._authorized():
                self._json(401, {"error": "Unauthorized"})
                return
            try:
                body = self._body()
                path = urlparse(self.path).path
                if path == "/api/chat":
                    self._json(200, {"reply": service.chat(str(body.get("message", "")))})
                elif path == "/api/event":
                    service.add_event(str(body.get("content", "")))
                    self._json(201, {"saved": True})
                elif path == "/api/goals":
                    self._json(201, service.propose_goal(str(body.get("title", "")), str(body.get("rationale", ""))))
                elif path == "/api/identity":
                    service.set_identity(str(body.get("field", "")), str(body.get("value", "")))
                    self._json(200, {"saved": True})
                elif path == "/api/cycle":
                    self._json(200, service.run_cycle())
                else:
                    self._json(404, {"error": "Not found"})
            except NoLanguageModelConfigured as exc:
                self._json(503, {"error": str(exc)})
            except (ValueError, json.JSONDecodeError) as exc:
                self._json(400, {"error": str(exc)})
            except Exception:
                self._json(500, {"error": "Internal server error"})

        def log_message(self, fmt, *args):
            super().log_message(fmt, *args)

    return Handler


def serve(host: str = "127.0.0.1", port: int = 8765) -> None:
    settings = Settings.from_env()
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    remote = host not in {"127.0.0.1", "localhost", "::1"}
    token = os.getenv("EGO_WEB_TOKEN", "").strip() or None
    if remote and (not token or len(token) < 32):
        raise RuntimeError("Remote binding requires EGO_WEB_TOKEN with at least 32 characters.")
    provider = None
    try:
        provider = OpenAICompatibleLanguageModel.from_env()
    except NoLanguageModelConfigured:
        pass
    service = EgoService(CognitiveCore(MemoryStore(settings.database_path)), provider, settings.deployment)
    if port == 8765 and os.getenv("PORT"):
        port = int(os.environ["PORT"])
    server = ThreadingHTTPServer((host, port), make_handler(service, token))
    print(f"EGO {settings.deployment.upper()} web UI listening on http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping EGO web server.")
    finally:
        server.server_close()
