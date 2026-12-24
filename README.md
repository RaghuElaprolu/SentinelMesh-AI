# SentinelMesh AI

**Zero Trust identity + AI tool security + server threat monitoring**  
Portfolio project by **Raghu Sri Pranav Elaprolu** · Python 3.11 · FastAPI · React · Docker

> SentinelMesh is an evidence-first security platform prototype. It demonstrates deterministic workload/tool authorization, request inspection, synthetic security-event ingestion, simple event correlation, auditable decisions and an operator dashboard. It is not a production SIEM, a certified security product, or a substitute for SPIFFE/SPIRE, a hardened service mesh, endpoint detection, or a security operations team.

## Why this project exists

Enterprise AI systems connect agents, tools, APIs and infrastructure. That creates a practical security boundary problem: **which workload is calling which tool, what is it allowed to do, what evidence supports the decision, and how can an operator investigate it?** SentinelMesh puts those questions into one small, runnable control plane.

## Implemented in this repository

- FastAPI service with health, event ingestion, dashboard summary, identity verification, MCP-style tool authorization, input inspection, read-only SQL checks, incident detection, incident explanation and human-review recording endpoints.
- Default-deny allow-list policy for demo workload IDs, tools and actions.
- Deterministic inspection rules for common instruction-override phrases, destructive SQL language and basic email/phone redaction.
- Synthetic event correlation for failed-login bursts and policy-denied operations.
- Hash-stamped JSONL audit records. **This is tamper-evident bookkeeping for a local demo, not a secure immutable audit store.**
- React + TypeScript dashboard shell with live API summary and recent events; illustrative trend chart is explicitly labelled as illustrative.
- Unit tests, Dockerfile, Compose file, CI workflow, threat model, architecture notes and evaluation report.

## Not yet implemented / production integration backlog

These are intentionally not represented as completed integrations:

1. Real SPIFFE/SPIRE X.509-SVID validation and automated rotation. The current identity module is a local demo registry.
2. Envoy sidecars and enforced mTLS between deployed services.
3. OPA runtime integration. The current policy engine is a small Python allow-list; OPA is a planned adapter.
4. Live MCP SDK server/client transport. `/api/v1/mcp/authorize` evaluates a tool request but does **not** execute it.
5. Wazuh agent/manager integration and real Linux audit log ingestion. Events are synthetic or API-submitted.
6. Persistent PostgreSQL event/incident storage. The API currently keeps operational records in process memory; the audit stream is local JSONL.
7. LangGraph orchestration and live LLM provider calls. The current analyst uses deterministic, evidence-bound templates. Optional provider integration is a future milestone.
8. Kubernetes manifests and hardened production deployment. Docker Compose is the local runnable target.

## Architecture

```mermaid
flowchart TD
  A[Workload / AI agent] --> B[Identity verification]
  B --> C[Input inspection]
  C --> D[Deterministic tool policy]
  D -->|Allow / Deny / Review| E[Decision + audit event]
  F[Server / auth telemetry] --> G[Event ingestion]
  E --> G
  G --> H[Rule-based event correlation]
  H --> I[Evidence-bound incident explanation]
  I --> J[Human review record]
  G --> K[Operator dashboard]
```

See [`docs/architecture/decisions.md`](docs/architecture/decisions.md), [`docs/threat_model.md`](docs/threat_model.md), and the generated architecture visual in [`docs/visuals/architecture.png`](docs/visuals/architecture.png).

## Quick start (local)

### 1. Python API

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
python -m pip install -e '.[dev]'
cp .env.example .env
uvicorn sentinelmesh.api.main:app --reload
```

Open `http://localhost:8000/docs` for interactive API documentation and `http://localhost:8000/health` for health status.

### 2. Run tests

```bash
PYTHONPATH=. pytest --cov=sentinelmesh --cov-report=term-missing
```

### 3. Seed synthetic events

With the API running in another terminal:

```bash
python scripts/seed_demo.py
curl -X POST http://localhost:8000/api/v1/incidents/detect
curl http://localhost:8000/api/v1/incidents
```

The seed script creates **synthetic test events**, not observations of actual attacks.

### 4. Dashboard

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. The dashboard reads the API summary from `http://localhost:8000`. Set `VITE_API_URL` if the API runs elsewhere.

### 5. Docker

```bash
docker compose up --build
```

The API is available at `http://localhost:8000`. For local demo mode, authentication is relaxed. **Do not deploy this configuration to a public network.**

## API overview

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/api/v1/dashboard/summary` | Dashboard counts and recent events |
| POST | `/api/v1/events` | Ingest a typed security event |
| POST | `/api/v1/identity/verify` | Verify a local demo workload ID |
| POST | `/api/v1/security/inspect` | Inspect text and redact basic contact PII |
| POST | `/api/v1/security/sql-check` | Validate a restricted read-only SQL string |
| POST | `/api/v1/mcp/authorize` | Evaluate identity, input flags and tool policy; no tool execution |
| POST | `/api/v1/incidents/detect` | Correlate in-memory events into incidents |
| GET | `/api/v1/incidents` | List detected incidents |
| GET | `/api/v1/incidents/{id}/analysis` | Evidence-bound deterministic explanation |
| POST | `/api/v1/approvals` | Record a human review decision; no remediation execution |

## Example: authorize a tool call

```bash
curl -X POST http://localhost:8000/api/v1/mcp/authorize \\
  -H 'Content-Type: application/json' \\
  -d '{"workload_id":"spiffe://sentinelmesh.local/workload/demo-agent","tool_name":"lookup_customer","requested_action":"read","arguments":{"customer_id":"C-104"}}'
```

Expected decision for the local demo allow-list: `allow`. Try `tool_name: "export_all"` to see default-deny behavior. The endpoint returns `execution_performed: false` because it is an authorization demonstration, not an MCP executor.

## Repository map

```text
sentinelmesh/       FastAPI application, schemas, policy and security services
frontend/           React + TypeScript operator dashboard
tests/              Unit and API behavior tests
data/               Local audit JSONL and synthetic data
scripts/            Synthetic demo seeding
docs/               Architecture, threat model, evaluation and operations
reports/            Reproducible evaluation summary and sample outputs
.github/workflows/  CI pipeline
```

## Security and limitations

- Local demo identities are **not cryptographic identities**. Use real SPIFFE/SPIRE SVID validation before any deployment.
- The input inspection rules are heuristic. They are not a complete prompt-injection classifier and can miss attacks or flag benign text.
- The SQL validator is a demonstration guardrail, not a SQL parser or database sandbox. Use a database-enforced read-only role, parameterized queries and a proper parser for production.
- The API's development mode has relaxed authentication. Configure strong authentication, authorization, TLS, secrets management, rate limiting and network controls before deployment.
- Event and incident state is in memory and resets on restart. The local audit file is not protected against an attacker with filesystem access.
- No automatic blocking, account lockout, process termination or infrastructure remediation is performed.
- Never test against systems you do not own or have explicit permission to assess.

## Evaluation

See [`docs/evaluation/benchmark.md`](docs/evaluation/benchmark.md), [`docs/evaluation/results.md`](docs/evaluation/results.md), [`docs/visuals/module_coverage.png`](docs/visuals/module_coverage.png), and [`reports/sample_demo_output.json`](reports/sample_demo_output.json). The included tests are deterministic unit tests over the implemented local behavior. Synthetic benchmark examples are clearly marked and must not be described as real-world detection accuracy.

## Roadmap

- [ ] Replace demo identity registry with SPIFFE/SPIRE X.509-SVID validation.
- [ ] Add Envoy mTLS integration tests.
- [ ] Replace Python allow-list with OPA/Rego policy bundle and decision logs.
- [ ] Implement MCP SDK gateway transport with per-tool execution sandbox.
- [ ] Add durable PostgreSQL persistence and migrations.
- [ ] Add Wazuh integration and signed/validated event ingestion.
- [ ] Add LangGraph investigation workflow with strict evidence references and provider fallback.
- [ ] Add RBAC, tenant isolation, secrets manager and rate limiting.
- [ ] Add Kubernetes deployment, network policies, Pod Security Standards and observability dashboards.

## Author

**Raghu Sri Pranav Elaprolu**  
AI Engineering · Agentic Systems · Quality Engineering  
GitHub and LinkedIn links should be added to the profile before publishing.
