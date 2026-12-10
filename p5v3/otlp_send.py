"""otlp_send.py: tiny OTLP/HTTP JSON log sender used by the custom collectors (standard protocol, no SDK needed)."""
import json, time, urllib.request
def send(resource, records, url="http://127.0.0.1:4318/v1/logs"):
    attr = lambda d: [{"key": k, "value": {"stringValue": str(v)}} for k, v in d.items()]
    body = {"resourceLogs": [{"resource": {"attributes": attr(resource)}, "scopeLogs": [{"scope": {"name": resource.get("collector.name", "custom")},
            "logRecords": [{"timeUnixNano": str(r.pop("_time_ns", time.time_ns())), "observedTimeUnixNano": str(time.time_ns()),
                            "body": {"stringValue": r.pop("_body")}, "attributes": attr(r)} for r in records]}]}]}
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=5).status
