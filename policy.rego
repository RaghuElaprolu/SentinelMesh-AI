package sentinelmesh.authz

import rego.v1

default allow := false

# Example policy bundle for the planned OPA adapter. The current API uses
# sentinelmesh/core/policy.py and does not load this file yet.
allow if {
  input.workload_id == "spiffe://sentinelmesh.local/workload/demo-agent"
  input.tool_name in {"lookup_customer", "search_knowledge"}
  input.action == "read"
  count(input.risk_flags) == 0
}

allow if {
  input.workload_id == "spiffe://sentinelmesh.local/workload/security-analyst"
  input.tool_name in {"search_knowledge", "get_security_events"}
  input.action == "read"
  count(input.risk_flags) == 0
}
