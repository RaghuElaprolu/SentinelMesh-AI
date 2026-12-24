"""Seed deterministic synthetic events through the local API."""
import json
import urllib.request

BASE = "http://127.0.0.1:8000/api/v1/events"
EVENTS = [
    {"event_type": "failed_login", "source": "auth-gateway", "severity": "medium", "description": "Failed login attempt", "actor_id": "user-demo-7"}
    for _ in range(6)
]
EVENTS += [
    {"event_type": "mcp_tool_denied", "source": "mcp-gateway", "severity": "high", "description": "Attempt to invoke export_all without permission", "actor_id": "spiffe://sentinelmesh.local/workload/demo-agent", "resource": "export_all"},
    {"event_type": "server_anomaly", "source": "host-monitor", "severity": "medium", "description": "Synthetic CPU baseline deviation", "actor_id": "server-demo-01"},
]
for event in EVENTS:
    req = urllib.request.Request(BASE, data=json.dumps(event).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as response:
        print(response.read().decode())
print("Seeded synthetic demo events. These are not real attack observations.")
