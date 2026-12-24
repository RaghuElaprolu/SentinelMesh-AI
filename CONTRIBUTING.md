# Contributing

1. Open an issue describing the problem or proposed change.
2. Create a focused branch from `develop`.
3. Add or update tests for behavior changes.
4. Run `PYTHONPATH=. pytest --cov=sentinelmesh --cov-report=term-missing`.
5. Update documentation and clearly label synthetic fixtures.
6. Open a pull request with scope, test evidence and known limitations.

Security-sensitive changes must include a threat-model update and must preserve default-deny behavior.
