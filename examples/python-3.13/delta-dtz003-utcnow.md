---
id: python-3.13/delta-dtz003-utcnow
title: "Replace datetime.utcnow() with timezone-aware datetime.now(UTC)"
node_type: Delta
tier: spec_example
target_tier: tier1_mechanical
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
  - datetime.utcnow
  - datetime.datetime.utcnow
  - datetime.timezone.utc
  - naive utc timestamp
source_url: "https://docs.astral.sh/ruff/rules/call-datetime-utcnow/"
source_license: "MIT (ruff) / PSF-2.0 (Python Docs)"
edges:
  REPLACED_BY:
    - "[[python-3.13/symbol-datetime-now-utc]]"
  FIX_WITH:
    - "[[python-3.13/idiom-aware-utc-now]]"
---

## Delta Summary
`datetime.datetime.utcnow()` is deprecated since Python 3.12 (returns a naive `datetime` lacking `tzinfo`) and triggers `ruff` rule `DTZ003`. Use `datetime.now(datetime.UTC)` (`UP017` prefers `datetime.UTC` over `datetime.timezone.utc` on Python 3.11+).

## Avoid (Deprecated)
<!-- ckl:expect-ruff=DTZ003 -->
```python
import datetime

ts = datetime.datetime.utcnow()
```

## Links
- `REPLACED_BY`: [[python-3.13/symbol-datetime-now-utc]]
- `FIX_WITH`: [[python-3.13/idiom-aware-utc-now]]
