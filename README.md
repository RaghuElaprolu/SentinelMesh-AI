# SentinelMesh AI

Zero Trust identity + AI tool security + synthetic event correlation

Portfolio project by Raghu Sri Pranav Elaprolu · Python 3.11 · FastAPI · React · Docker

SentinelMesh is an evidence-first security control plane prototype for AI tool calls. When an agent or service requests a tool, it checks workload identity, inspects inputs, evaluates a default-deny policy, correlates security events, and writes hash-stamped JSONL audit records—prioritizing deterministic replayability and operator traceability over black-box automation. It is a local prototype, not a production SIEM, certified security product, or substitute for SPIFFE/SPIRE, hardened mTLS meshes, EDR, or a SOC.

## Why this exists

Enterprise AI workflows fail quietly when tool execution outpaces accountability: which workload called which tool, under what policy, with what evidence, and how does an operator reconstruct the decision? SentinelMesh puts identity checks, guardrails, correlation, human approval records, and a minimal dashboard behind one FastAPI service.

## What is implemented

* **FastAPI control plane:** Health, event ingestion, dashboard summary, identity verification, MCP-style tool authorization, text inspection, read-only SQL checks, incident detection, deterministic incident analysis, and human-review logging.
* **Policy & guardrails:** Default-deny allow-lists for demo workloads/tools/actions; heuristic checks for instruction-override phrasing, destructive SQL, and basic email/phone redaction.
* **Correlation & auditability:** In-memory event correlation for failed-login bursts and policy-denied operations, paired with hash-stamped JSONL records (tamper-evident local bookkeeping, not an immutable store).
* **Operator UI & ops baseline:** React + TypeScript dashboard shell backed by the API (trend chart explicitly marked illustrative), unit tests, Dockerfile, Compose file, CI workflow, threat model, architecture notes, and evaluation docs.

## Architecture

```text
Client / Agent ──▶ FastAPI Control Plane
                     ├─ Identity & Policy (demo registry, default-deny allow-list)
                     ├─ Guardrails (heuristic prompt scan, SQL check, PII redaction)
                     ├─ Correlator (in-memory bursts/denials) ──▶ JSONL Audit Log
                     └─ React + TypeScript Dashboard (summary, events, review state)

```

## Quick start (local)

### 1. Python API

```bash
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -e '.[dev]'
cp .env.example .env
uvicorn sentinelmesh.api.main:app --reload

```

* Interactive docs: `http://localhost:8000/docs`
* Health check: `http://localhost:8000/health`

### 2. Tests

```bash
PYTHONPATH=. pytest --cov=sentinelmesh --cov-report=term-missing

```

### 3. Seed synthetic events & detect incidents

With the API running in a second terminal:

```bash
python scripts/seed_demo.py
curl -X POST http://localhost:8000/api/v1/incidents/detect
curl http://localhost:8000/api/v1/incidents

```

*(Seeded events are synthetic fixtures, not live attack telemetry.)*

### 4. Dashboard

```bash
cd frontend
npm install
npm run dev

```

Opens on `http://localhost:5173` (expects API at `http://localhost:8000`; override with `VITE_API_URL`).

### 5. Docker

```bash
docker compose up --build

```

Local demo mode uses relaxed auth—do not expose this configuration to a public network.

## API overview

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Service health check |
| `GET` | `/api/v1/dashboard/summary` | Aggregate counts and recent events |
| `POST` | `/api/v1/events` | Ingest a typed security event |
| `POST` | `/api/v1/identity/verify` | Verify a local demo workload ID |
| `POST` | `/api/v1/security/inspect` | Scan text and redact basic contact PII |
| `POST` | `/api/v1/security/sql-check` | Validate a restricted read-only SQL string |
| `POST` | `/api/v1/mcp/authorize` | Evaluate identity, input flags, and policy (`execution_performed: false`) |
| `POST` | `/api/v1/incidents/detect` | Correlate in-memory events into incidents |
| `GET` | `/api/v1/incidents` | List detected incidents |
| `GET` | `/api/v1/incidents/{id}/analysis` | Deterministic, evidence-bound explanation |
| `POST` | `/api/v1/approvals` | Record human review decision (no remediation executed) |

### Example: tool authorization

```bash
curl -X POST http://localhost:8000/api/v1/mcp/authorize \
  -H 'Content-Type: application/json' \
  -d '{
    "workload_id": "spiffe://sentinelmesh.local/workload/demo-agent",
    "tool_name": "lookup_customer",
    "requested_action": "read",
    "arguments": {"customer_id": "C-104"}
  }'

```

**Sample response (illustrative shape for a denied request such as `"export_all"`):**

```json
{
  "decision": "deny",
  "workload_id": "spiffe://sentinelmesh.local/workload/demo-agent",
  "tool_name": "export_all",
  "requested_action": "read",
  "reason": "Tool not on default-deny allow-list for this workload",
  "execution_performed": false,
  "audit_hash": "<sha256-record-hash>"
}

```

`lookup_customer` returns `allow` on the demo allow-list; `"export_all"` exercises default-deny. Both return `execution_performed: false` because authorization is decoupled from execution. *(Replace the illustrative JSON above with your exact output from `reports/sample_demo_output.json` when committing.)*

## Repository map

* `sentinelmesh/` — FastAPI app, schemas, policy, and security services
* `frontend/` — React + TypeScript operator dashboard
* `tests/` — Unit and API behavior tests
* `data/` — Local JSONL audit output and synthetic fixtures
* `scripts/` — Demo seeding utilities
* `docs/` — Architecture, threat model, evaluation, and operations notes
* `reports/` — Reproducible evaluation summary and sample outputs
* `.github/workflows/` — CI pipeline

## Intentional stubs & roadmap

| Area | Current state | Production target |
| --- | --- | --- |
| Workload identity | Local demo registry | SPIFFE/SPIRE X.509-SVID + rotation |
| Service transport | Unenforced local calls | Envoy sidecars + mTLS |
| Policy engine | Python allow-list | OPA runtime adapter |
| MCP integration | Authorization check only | Live MCP SDK server/client transport |
| Telemetry | Synthetic / API events | Wazuh + Linux audit ingestion |
| State storage | In-memory + local JSONL | PostgreSQL + hardened audit sink |
| Analyst layer | Deterministic templates | LangGraph + optional LLM provider |
| Deployment | Docker Compose | Kubernetes + hardened manifests |

## Security & limitations

* **Demo trust boundaries:** Workload IDs are not cryptographic; dev auth is relaxed. Add TLS, authz, secrets management, rate limiting, and network controls before any deployment.
* **Heuristic guardrails:** Prompt-injection checks and SQL validation are demos, not full parsers, sandboxes, or classifiers—expect false positives and misses.
* **No automated response:** No blocking, lockouts, process kills, or infrastructure remediation occurs.
* **Scope:** Test only against systems you own or have explicit authorization to assess.

## Evaluation & threat model

* **Design & threat analysis:** `docs/threat-model.md` (if named differently in `docs/`, update the path)
* **Benchmarks & results:** `docs/evaluation/benchmark.md`, `docs/evaluation/results.md`, and `reports/sample_demo_output.json`
* **Coverage visual:** `docs/visuals/module_coverage.png`

Run `PYTHONPATH=. pytest --cov=sentinelmesh --cov-report=term-missing` locally to reproduce the deterministic unit test suite. Treat synthetic benchmark figures as local regression checks, not real-world detection rates.

## Author

Raghu Sri Pranav Elaprolu

Forward Deployed / AI Engineer
