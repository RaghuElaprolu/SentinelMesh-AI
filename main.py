from collections import Counter
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sentinelmesh.core.config import settings
from sentinelmesh.core.policy import evaluate_tool_call
from sentinelmesh.core.schemas import ApprovalRequest, SecurityEvent, ToolCall
from sentinelmesh.services.analyst import explain_incident
from sentinelmesh.services.audit import append_audit
from sentinelmesh.services.detection import detect_incidents
from sentinelmesh.services.identity import verify_demo_identity
from sentinelmesh.services.inspection import inspect_text, validate_read_only_sql

app = FastAPI(title="SentinelMesh AI", version="0.1.0", description="Evidence-first Zero Trust and AI workload security portfolio MVP")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://localhost:3000"], allow_methods=["*"], allow_headers=["*"])
EVENTS: list[SecurityEvent] = []
INCIDENTS = []
APPROVALS: list[dict] = []


def authorize(x_api_key: str | None = Header(default=None)) -> None:
    if settings.app_env != "development" and x_api_key != settings.api_key:
        raise HTTPException(status_code=401, detail="Missing or invalid API key")


@app.get("/health")
def health():
    return {"status": "ok", "service": "sentinelmesh-api", "environment": settings.app_env}


@app.get("/api/v1/dashboard/summary", dependencies=[Depends(authorize)])
def dashboard_summary():
    severity = Counter(i.severity.value for i in INCIDENTS)
    return {
        "workload_identities": 3,
        "events_ingested": len(EVENTS),
        "tool_calls_inspected": sum(e.event_type.startswith("mcp_") for e in EVENTS),
        "open_incidents": sum(i.status == "open" for i in INCIDENTS),
        "severity": dict(severity),
        "recent_events": [e.model_dump(mode="json") for e in EVENTS[-8:][::-1]],
    }


@app.post("/api/v1/events", dependencies=[Depends(authorize)])
def ingest_event(event: SecurityEvent):
    EVENTS.append(event)
    append_audit({"action": "event_ingested", "event_id": event.event_id, "event_type": event.event_type, "actor_id": event.actor_id})
    return {"accepted": True, "event_id": event.event_id}


@app.post("/api/v1/security/inspect", dependencies=[Depends(authorize)])
def inspect_payload(payload: dict):
    text = str(payload.get("text", ""))
    result = inspect_text(text)
    return {"flags": result.flags, "redacted_text": result.redacted_text, "pii_found": result.pii_found}


@app.post("/api/v1/security/sql-check", dependencies=[Depends(authorize)])
def sql_check(payload: dict):
    accepted, reason = validate_read_only_sql(str(payload.get("sql", "")))
    return {"accepted": accepted, "reason": reason}


@app.post("/api/v1/identity/verify", dependencies=[Depends(authorize)])
def identity_verify(payload: dict):
    result = verify_demo_identity(str(payload.get("workload_id", "")))
    return result.__dict__


@app.post("/api/v1/mcp/authorize", dependencies=[Depends(authorize)])
def authorize_tool_call(call: ToolCall):
    identity = verify_demo_identity(call.workload_id)
    inspection_text = f"{call.tool_name} {call.requested_action} {call.arguments}"
    inspection = inspect_text(inspection_text)
    if not identity.valid:
        decision = {"decision": "deny", "risk_score": 100, "reasons": [identity.reason], "requires_human_approval": False}
    else:
        policy = evaluate_tool_call(call, inspection.flags)
        decision = policy.model_dump(mode="json")
    append_audit({"action": "mcp_authorization", "workload_id": call.workload_id, "tool_name": call.tool_name, "decision": decision})
    event = SecurityEvent(event_type="mcp_tool_allowed" if decision["decision"] == "allow" else "mcp_tool_denied", source="mcp-gateway", severity="low" if decision["decision"] == "allow" else "high", description="; ".join(decision["reasons"]), actor_id=call.workload_id, resource=call.tool_name)
    EVENTS.append(event)
    return {"identity": identity.__dict__, "inspection_flags": inspection.flags, "authorization": decision, "execution_performed": False, "note": "This endpoint evaluates authorization only; it does not execute the requested tool."}


@app.post("/api/v1/incidents/detect", dependencies=[Depends(authorize)])
def run_detection():
    found = detect_incidents(EVENTS)
    existing = {(i.title, tuple(sorted(i.event_ids))) for i in INCIDENTS}
    new_incidents = [i for i in found if (i.title, tuple(sorted(i.event_ids))) not in existing]
    INCIDENTS.extend(new_incidents)
    return {"incidents_created": len(new_incidents), "incidents": [i.model_dump(mode="json") for i in new_incidents]}


@app.get("/api/v1/incidents", dependencies=[Depends(authorize)])
def list_incidents():
    return [i.model_dump(mode="json") for i in INCIDENTS]


@app.get("/api/v1/incidents/{incident_id}/analysis", dependencies=[Depends(authorize)])
def incident_analysis(incident_id: str):
    incident = next((i for i in INCIDENTS if i.incident_id == incident_id), None)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    return explain_incident(incident)


@app.post("/api/v1/approvals", dependencies=[Depends(authorize)])
def record_approval(request: ApprovalRequest):
    incident = next((i for i in INCIDENTS if i.incident_id == request.incident_id), None)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    record = request.model_dump()
    APPROVALS.append(record)
    append_audit({"action": "human_review_recorded", **record})
    return {"recorded": True, "approval": record, "note": "Approval is recorded for audit; no infrastructure remediation is executed."}
