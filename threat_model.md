# Threat model (v0.1)

## Assets

- Workload identities and trust metadata
- Tool permissions and policy decisions
- Server and authentication events
- Sensitive values submitted to tools
- Incident evidence and audit records
- API credentials and provider secrets

## Trust boundaries

1. Workload to identity verifier
2. AI agent to MCP authorization gateway
3. API to event store / audit stream
4. Event pipeline to analyst workflow
5. Operator browser to control-plane API

## Threats and mitigations in this prototype

| Threat | Prototype mitigation | Remaining gap |
|---|---|---|
| Unknown workload attempts tool use | Demo identity allow-list; default deny | No cryptographic SVID validation yet |
| Tool privilege escalation | Explicit workload/tool/action map | No tenant-aware policy or OPA integration |
| Prompt injection-like content | Heuristic pattern inspection | Heuristics are incomplete and bypassable |
| Destructive SQL request | Restricted read-only string checks | Not a full parser or database boundary |
| Contact PII in text | Basic email/phone redaction | Not comprehensive PII detection |
| Failed-login burst | Threshold-based correlation | No source IP/time-window aggregation yet |
| Audit record alteration | SHA-256 record hash | No chained signatures, WORM storage or remote replication |
| LLM hallucinated investigation | Deterministic evidence-bound report | No LLM integration in v0.1 |
| Unauthorized API access | API key dependency outside development | Demo mode relaxes auth; no RBAC/OIDC |

## Out of scope

Exploit execution, malware payload handling, credential harvesting, offensive scanning and automatic host remediation are out of scope. Tests use synthetic events and local fixtures.

## Production hardening priorities

1. OIDC/RBAC and tenant isolation.
2. SPIFFE/SPIRE SVID validation and Envoy mTLS.
3. OPA policy bundles with signed releases.
4. Durable database with encryption, backups and migrations.
5. Append-only remote audit storage with integrity verification.
6. Rate limits, request size limits, input schema validation and dependency scanning.
7. Explicit operator approval and least-privilege response adapters.
