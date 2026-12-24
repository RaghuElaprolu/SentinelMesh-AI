from collections import defaultdict
from sentinelmesh.core.schemas import Incident, SecurityEvent, Severity


def detect_incidents(events: list[SecurityEvent]) -> list[Incident]:
    by_actor: dict[str, list[SecurityEvent]] = defaultdict(list)
    for event in events:
        if event.actor_id:
            by_actor[event.actor_id].append(event)
    incidents: list[Incident] = []
    for actor, actor_events in by_actor.items():
        failed = [e for e in actor_events if e.event_type == "failed_login"]
        policy = [e for e in actor_events if e.event_type in {"policy_denied", "mcp_tool_denied"}]
        if len(failed) >= 5:
            incidents.append(Incident(
                title=f"Repeated authentication failures for {actor}", severity=Severity.high,
                event_ids=[e.event_id for e in failed],
                evidence=[f"{len(failed)} failed login events observed in supplied event batch."],
                explanation="A burst of failed authentication events crossed the demo threshold of five.",
                recommended_action="Verify the account owner and inspect source telemetry; consider a temporary lockout under approved policy.",
            ))
        if policy:
            incidents.append(Incident(
                title=f"Unauthorized operation attempts by {actor}", severity=Severity.high,
                event_ids=[e.event_id for e in policy],
                evidence=[e.description for e in policy],
                explanation="One or more security policy denials were recorded for this actor.",
                recommended_action="Review workload identity, assigned permissions and related requests.",
            ))
    return incidents
