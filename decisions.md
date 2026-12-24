# Architecture decisions

## ADR-001: Enforcement is deterministic

**Decision:** Authorization and allow/deny decisions are made by deterministic policy code, not an LLM.  
**Reason:** LLM output is probabilistic and should not be the security reference monitor.  
**Trade-off:** The initial allow-list is intentionally small and requires explicit policy maintenance.

## ADR-002: Separate inspection from authorization

Input inspection reports risk flags; the policy layer combines those flags with identity and tool permissions. This makes each stage independently testable and auditable.

## ADR-003: Evidence-bound analyst output

The current analyst uses incident evidence and deterministic templates. Future LLM summaries must cite event IDs and must not add facts absent from the event store.

## ADR-004: Local identity registry is a development adapter

The demo registry makes local tests repeatable. Production must validate SPIFFE X.509-SVIDs, trust bundles, expiry, rotation and workload attestation using SPIRE APIs.

## ADR-005: No automatic remediation in v0.1

The API records a human review decision but performs no infrastructure action. A later response adapter must use narrowly scoped permissions, idempotency keys, approval expiry and rollback procedures.
