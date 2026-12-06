---
id: python-3.13/idiom-aware-utc-now
title: "Canonical timezone-aware UTC timestamp helper"
node_type: Idiom
tier: spec_example
target_tier: tier2_ckd_verified
lang: python
min_ver: "3.11"
max_ver: "3.13"
verified_compiler: "Python 3.13.14; ruff 0.12.1"
verified_at: "2026-12-06"
status: active
trigger_codes:
  - DTZ003
  - UP017
aliases:
  - utc isoformat
  - timezone aware timestamp python
source_url: "https://docs.python.org/3.13/library/datetime.html#datetime.UTC"
source_license: "PSF-2.0 (Python Docs)"
edges:
  REQUIRES:
    - "[[python-3.13/symbol-datetime-now-utc]]"
  GOTCHA:
    - "[[python-3.13/delta-dtz003-utcnow]]"
---

## Verified Idiom
Always pass `tz=datetime.UTC` and serialize with `.isoformat()` when emitting UTC timestamps.

<!-- ckl:verify -->
```python
from datetime import UTC, datetime


def utc_now_iso() -> str:
    return datetime.now(tz=UTC).isoformat()


stamp = utc_now_iso()
assert stamp.endswith("+00:00")
```

## Links
- `REQUIRES`: [[python-3.13/symbol-datetime-now-utc]]
- `GOTCHA`: [[python-3.13/delta-dtz003-utcnow]]
