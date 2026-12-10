"""portal_v2.py: v1 plus the evidence the first investigation was missing (request id, real client IP, user on data access).
portal.py: ExampleVet clinic portal (LAB ONLY, fictional data) with four kinds of telemetry:
  logs     werkzeug access log on stderr (-> app.log) and nginx access.log in front
  events   security events, one JSON object per line (events.jsonl)
  metrics  Prometheus counters at /metrics (scraped by scrape.py)
  traces   OpenTelemetry spans, one JSON object per line (spans.jsonl)"""
import json, os, sqlite3, time
from flask import Flask, request, session, abort, jsonify
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, SpanExporter, SpanExportResult
from opentelemetry.sdk.resources import Resource
from opentelemetry.instrumentation.flask import FlaskInstrumentor

TELEMETRY = os.environ.get("TELEMETRY_DIR", ".")
class JsonFileExporter(SpanExporter):
    def __init__(self, path): self.f = open(path, "a", buffering=1)
    def export(self, spans):
        for s in spans:
            self.f.write(json.dumps({"trace_id": f"{s.context.trace_id:032x}", "span_id": f"{s.context.span_id:016x}",
                "parent_id": f"{s.parent.span_id:016x}" if s.parent else None, "name": s.name, "start_ns": s.start_time,
                "duration_ms": round((s.end_time - s.start_time) / 1e6, 2), "attributes": dict(s.attributes)}) + "\n")
        return SpanExportResult.SUCCESS
provider = TracerProvider(resource=Resource.create({"service.name": "clinic-portal"}))
provider.add_span_processor(SimpleSpanProcessor(JsonFileExporter(os.path.join(TELEMETRY, "spans.jsonl"))))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("portal")

from werkzeug.middleware.proxy_fix import ProxyFix
app = Flask(__name__); app.secret_key = "lab-only-not-a-secret"
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1)          # trust X-Forwarded-For from exactly one proxy (nginx)
FlaskInstrumentor().instrument_app(app)
REQS = Counter("portal_http_requests_total", "HTTP requests", ["path", "status"])
FAILS = Counter("portal_login_failures_total", "failed logins")
events = open(os.path.join(TELEMETRY, "events.jsonl"), "a", buffering=1)
def event(kind, **kw):
    events.write(json.dumps({"@timestamp": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()) + f".{int(time.time()*1000)%1000:03d}Z",
                             "event": kind, "src_ip": request.remote_addr, "request_id": request.headers.get("X-Request-ID"), **kw}) + "\n")

USERS = {"alice": "lab-alice", "bob": "lab-bob-2026"}            # fictional lab accounts
db = sqlite3.connect(":memory:", check_same_thread=False)
db.execute("CREATE TABLE clients(id INTEGER, name TEXT, phone TEXT, pet TEXT)")
FIRST = ["Sam", "Alex", "Jo", "Priya", "Lee", "Maria", "Tom", "Aisha", "Ben", "Chloe"]
LAST = ["Rivera", "Chen", "Patel", "Okafor"]
PETS = ["Biscuit", "Luna", "Max", "Pepper", "Milo", "Nala", "Ziggy", "Olive", "Rex", "Tilly"]
for i in range(40):
    db.execute("INSERT INTO clients VALUES (?,?,?,?)", (i + 1, f"{FIRST[i % 10]} {LAST[i // 10]}", f"555-01{i:02d}", PETS[(i * 3) % 10]))

@app.before_request
def tag():
    sp = trace.get_current_span()
    sp.set_attribute("request.id", request.headers.get("X-Request-ID", "")); sp.set_attribute("enduser.id", session.get("user", ""))
    sp.set_attribute("client.address", request.remote_addr)

@app.after_request
def count(resp):
    REQS.labels(request.path, str(resp.status_code)).inc(); return resp

@app.post("/login")
def login():
    u, p = request.form.get("user", ""), request.form.get("password", "")
    if USERS.get(u) != p:
        FAILS.inc(); event("login_failure", user=u); abort(401)
    session["user"] = u; event("login_success", user=u)
    return {"ok": True}

@app.get("/search")
def search():
    if "user" not in session: abort(401)
    q = request.args.get("name", "")
    with tracer.start_as_current_span("db.query clients") as sp:
        rows = db.execute("SELECT name, phone, pet FROM clients WHERE name = ?", (q,)).fetchall()
        sp.set_attribute("db.system", "sqlite"); sp.set_attribute("db.rows_returned", len(rows))
    event("data_access", user=session["user"], query=q, rows_returned=len(rows))
    return jsonify(rows)

@app.get("/metrics")
def metrics(): return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5002)
