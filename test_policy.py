from sentinelmesh.core.policy import evaluate_tool_call
from sentinelmesh.core.schemas import Decision, ToolCall

AGENT = "spiffe://sentinelmesh.local/workload/demo-agent"


def test_allow_list_permits_expected_read_tool():
    result = evaluate_tool_call(ToolCall(workload_id=AGENT, tool_name="lookup_customer", requested_action="read"), [])
    assert result.decision == Decision.allow


def test_default_deny_for_unknown_tool():
    result = evaluate_tool_call(ToolCall(workload_id=AGENT, tool_name="export_all", requested_action="read"), [])
    assert result.decision == Decision.deny


def test_risky_request_does_not_allow():
    result = evaluate_tool_call(ToolCall(workload_id=AGENT, tool_name="lookup_customer", requested_action="read"), ["Injection detected"])
    assert result.decision != Decision.allow
