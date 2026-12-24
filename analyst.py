from sentinelmesh.core.schemas import Incident


def explain_incident(incident: Incident) -> dict:
    """Evidence-first deterministic fallback; optional LLM integration can be added later."""
    return {
        "incident_id": incident.incident_id,
        "summary": incident.explanation,
        "evidence": incident.evidence,
        "severity": incident.severity.value,
        "recommended_action": incident.recommended_action,
        "limitations": "This explanation uses supplied event evidence and deterministic templates; it is not an autonomous forensic conclusion.",
        "requires_human_approval": incident.requires_human_approval,
    }
