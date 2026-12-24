from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass
class IdentityResult:
    valid: bool
    workload_id: str
    mechanism: str
    reason: str


KNOWN_DEMO_IDENTITIES = {
    "spiffe://sentinelmesh.local/workload/demo-agent",
    "spiffe://sentinelmesh.local/workload/security-analyst",
    "spiffe://sentinelmesh.local/workload/mcp-gateway",
}


def verify_demo_identity(workload_id: str, expires_at: datetime | None = None) -> IdentityResult:
    """Local simulation only. Production deployments must validate SPIFFE X.509-SVIDs."""
    if workload_id not in KNOWN_DEMO_IDENTITIES:
        return IdentityResult(False, workload_id, "demo-registry", "Unknown workload identity.")
    if expires_at and expires_at <= datetime.now(timezone.utc):
        return IdentityResult(False, workload_id, "demo-registry", "Identity credential is expired.")
    return IdentityResult(True, workload_id, "demo-registry", "Known local demo identity.")
