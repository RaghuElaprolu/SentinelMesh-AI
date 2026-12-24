# Local test run results

**Recorded run:** 24 December 2026 (development environment)  
**Runtime:** Python 3.13.5  
**Command:** `PYTHONPATH=. pytest --cov=sentinelmesh --cov-report=term-missing`

```text
16 passed
0 failed
Total statement coverage: 89%
```

This verifies the included local test cases only. The package metadata targets Python 3.11+, but the captured run was performed on Python 3.13.5. CI is configured for Python 3.11; a CI run should be completed after pushing the repository. Editable package registration and import were verified with `pip install -e . --no-build-isolation --no-deps`. Full dependency installation was not verified because this execution environment could not reach the package index. Tests were run directly from the repository with `PYTHONPATH=.` using dependencies already available in the environment.
