from datetime import datetime, timezone
from enum import StrEnum
from uuid import uuid4
from pydantic import BaseModel, Field, ConfigDict


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Severity(StrEnum):
    critical = "critical"
    high = "high"
    medium = "medium"
    low = "low"


class Decision(StrEnum):
    allow = "allow"
    deny = "deny"
    review = "review"


class SecurityEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")
    event_id: str = Field(default_factory=lambda: str(uuid4()))
    event_type: str
    source: str
    severity: Severity = Severity.low
    description: str
    actor_id: str | None = None
    resource: str | None = None
    attributes: dict[str, str | int | float | bool | None] = Field(default_factory=dict)
    occurred_at: datetime = Field(default_factory=utcnow)


class ToolCall(BaseModel):
    model_config = ConfigDict(extra="forbid")
    workload_id: str
    tool_name: str
    arguments: dict[str, object] = Field(default_factory=dict)
    requested_action: str = "read"


class PolicyDecision(BaseModel):
    decision_id: str = Field(default_factory=lambda: str(uuid4()))
    decision: Decision
    risk_score: int = Field(ge=0, le=100)
    reasons: list[str]
    requires_human_approval: bool = False
    policy_version: str = "2026-12-01"


class Incident(BaseModel):
    incident_id: str = Field(default_factory=lambda: f"INC-{uuid4().hex[:8].upper()}")
    title: str
    severity: Severity
    status: str = "open"
    event_ids: list[str]
    evidence: list[str]
    explanation: str
    recommended_action: str
    requires_human_approval: bool = True
    created_at: datetime = Field(default_factory=utcnow)


class ApprovalRequest(BaseModel):
    incident_id: str
    approved: bool
    reviewer: str = Field(min_length=2, max_length=100)
    note: str = Field(default="", max_length=1000)
