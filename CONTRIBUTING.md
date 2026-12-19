# Contributing

- Pure standard library only; Python >= 3.10. No new dependencies.
- Every metric needs a unit test with hand-checkable numbers.
- Ratios must be computed from summed numerators/denominators.
- Missing data is reported, never zero-filled or silently dropped.
- Demo/test data must be synthetic. Never commit real business data,
  account names, or credentials.

Run the suite:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```
