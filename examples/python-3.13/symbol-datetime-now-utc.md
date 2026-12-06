---
id: python-3.13/symbol-datetime-now-utc
title: "datetime.datetime.now(tz=datetime.UTC) signature"
node_type: Symbol
tier: spec_example
target_tier: tier1_mechanical
lang: python
min_ver: "3.11"
max_ver: "3.13"
verified_compiler: "Python 3.13.14; ruff 0.12.1"
verified_at: "2026-12-06"
status: active
trigger_codes:
  - UP017
aliases:
  - datetime.now
  - datetime.UTC
  - current utc datetime
source_url: "https://docs.python.org/3.13/library/datetime.html#datetime.datetime.now"
source_license: "PSF-2.0 (Python Docs)"
edges:
  GOTCHA:
    - "[[python-3.13/delta-dtz003-utcnow]]"
  FIX_WITH:
    - "[[python-3.13/idiom-aware-utc-now]]"
---

## Exact Signature
`classmethod datetime.datetime.now(tz: tzinfo | None = None) -> datetime`  
`datetime.UTC` — constant alias for `datetime.timezone.utc` (Python 3.11+).

## Behavior
- Passing `tz=datetime.UTC` returns a timezone-aware `datetime` (`dt.tzinfo is datetime.UTC`).
- Omitting `tz` returns a naive local `datetime` (`dt.tzinfo is None`).

## Verified Check
<!-- ckl:verify -->
```python
import datetime

dt = datetime.datetime.now(tz=datetime.UTC)
assert dt.tzinfo is datetime.UTC
```

## Links
- `GOTCHA`: [[python-3.13/delta-dtz003-utcnow]]
- `FIX_WITH`: [[python-3.13/idiom-aware-utc-now]]
