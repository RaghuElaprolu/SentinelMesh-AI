# Evaluation protocol and results

## What was tested

The repository includes deterministic unit tests for:
- Instruction-override pattern detection.
- Basic email redaction.
- Read-only SQL acceptance and destructive/multiple-statement rejection.
- Allowed and default-deny tool policy decisions.
- Known/unknown demo identity behavior.
- Failed-login burst incident creation.

## How to reproduce

```bash
python -m pip install -e '.[dev]'
pytest --cov=sentinelmesh --cov-report=term-missing
```

## Interpretation

The tests verify selected code paths, not broad attack detection performance. The test suite is not a representative cybersecurity dataset and does not establish precision, recall, F1, production security, or resistance to adaptive attackers. No model accuracy claim is made.

## Evaluation extension plan

Create versioned benign and adversarial fixtures, define ground-truth labels, split by scenario family to avoid near-duplicate leakage, freeze the evaluation set, then report confusion matrices, precision, recall, F1, false-positive rate and latency. Report results separately for each control: identity, authorization, text inspection, SQL validation and event correlation.
