# waitforever

Find network calls without a timeout in Python packages.

The source is parsed, never run. A call counts as missing when no timeout is passed, and as unclear when it passes **kwargs. Tests, examples, docs and vendored copies are skipped.

```
PYTHONPATH=src python3 -m waitforever.census ../packedby/results/raw && python3 src/waitforever/summary.py
PYTHONPATH=src python3 tests/live_hang.py
```

Results: [results/RESULTS.md](results/RESULTS.md). Tests: `PYTHONPATH=src python3 -m pytest tests`.

MIT licence.
