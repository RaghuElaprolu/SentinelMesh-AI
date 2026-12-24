from sentinelmesh.core.schemas import SecurityEvent
from sentinelmesh.services.detection import detect_incidents
from sentinelmesh.services.identity import verify_demo_identity


def test_known_identity_accepted():
    assert verify_demo_identity("spiffe://sentinelmesh.local/workload/demo-agent").valid


def test_unknown_identity_rejected():
    assert not verify_demo_identity("spiffe://attacker/workload/root").valid


def test_failed_login_burst_creates_incident():
    events = [SecurityEvent(event_type="failed_login", source="auth", actor_id="user-7", description="bad password") for _ in range(5)]
    incidents = detect_incidents(events)
    assert len(incidents) == 1
    assert incidents[0].severity.value == "high"
