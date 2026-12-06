---
id: python-3.13/gotcha-b006-mutable-default
title: "Mutable default argument shared across calls (B006)"
node_type: Gotcha
tier: spec_example
target_tier: tier1_mechanical
lang: python
min_ver: "3.8"
max_ver: "3.13"
verified_compiler: "Python 3.13.14; ruff 0.12.1"
verified_at: "2026-12-06"
status: active
trigger_codes:
  - B006
aliases:
  - mutable default list
  - shared default argument
  - def f(x=[])
source_url: "https://docs.astral.sh/ruff/rules/mutable-argument-default/"
source_license: "MIT (ruff) / PSF-2.0 (Python Docs)"
edges:
  FIX_WITH:
    - "[[python-3.13/idiom-none-sentinel-default]]"
---

## Pitfall
Python evaluates default parameter values once at function definition time. Using `list`, `dict`, or `set` literals as defaults causes state to leak across independent calls (`ruff` rule `B006`).

## Avoid (State Leakage)
<!-- ckl:expect-ruff=B006 -->
```python
def append_item(item: int, bucket: list[int] = []) -> list[int]:
    bucket.append(item)
    return bucket
```

## Links
- `FIX_WITH`: [[python-3.13/idiom-none-sentinel-default]]
