from sentinelmesh.core.schemas import Decision, PolicyDecision, ToolCall

# Explicit allow-list: unknown workloads, tools and actions are denied by default.
POLICY: dict[str, dict[str, set[str]]] = {
    "spiffe://sentinelmesh.local/workload/demo-agent": {
        "lookup_customer": {"read"},
        "search_knowledge": {"read"},
    },
    "spiffe://sentinelmesh.local/workload/security-analyst": {
        "search_knowledge": {"read"},
        "get_security_events": {"read"},
    },
}


def evaluate_tool_call(call: ToolCall, risk_flags: list[str]) -> PolicyDecision:
    reasons: list[str] = []
    permissions = POLICY.get(call.workload_id, {})
    allowed_actions = permissions.get(call.tool_name, set())
    if call.requested_action not in allowed_actions:
        reasons.append("No matching workload/tool/action permission (default deny).")
    if risk_flags:
        reasons.extend(risk_flags)

    score = min(100, (45 if not allowed_actions or call.requested_action not in allowed_actions else 0)
                + min(55, len(risk_flags) * 20))
    if reasons:
        decision = Decision.deny if score >= 45 else Decision.review
    else:
        decision = Decision.allow
    return PolicyDecision(
        decision=decision,
        risk_score=score,
        reasons=reasons or ["Workload identity and requested action match the local allow-list."],
        requires_human_approval=decision == Decision.review,
    )
