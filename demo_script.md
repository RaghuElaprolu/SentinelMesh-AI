# 5-minute demo script

1. Start the API and dashboard; show `/health` and the dashboard state.
2. Submit a valid demo identity and an unknown identity to `/api/v1/identity/verify`.
3. Authorize `lookup_customer` for the demo agent; show an allow decision.
4. Change the tool to `export_all`; show default-deny and the reason.
5. Submit a prompt-injection-like string to `/api/v1/security/inspect`; show the heuristic flag.
6. Submit a destructive SQL statement to `/api/v1/security/sql-check`; show rejection.
7. Run `python scripts/seed_demo.py`, then trigger incident detection.
8. Open the incident analysis endpoint and show evidence-bound explanation.
9. Explain that the dashboard trend is illustrative and the events are synthetic.
10. Close with the production integration roadmap: SPIRE, Envoy, OPA, Wazuh, durable storage and hardened Kubernetes.
