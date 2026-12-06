---
id: python-3.13/idiom-none-sentinel-default
title: "Use None sentinel for fresh container defaults (PEP 695)"
node_type: Idiom
tier: spec_example
target_tier: tier2_ckd_verified
lang: python
min_ver: "3.12"
max_ver: "3.13"
verified_compiler: "Python 3.13.14; ruff 0.12.1"
verified_at: "2026-12-06"
status: active
trigger_codes:
  - B006
aliases:
  - none sentinel list default
  - safe mutable default python
source_url: "https://docs.python.org/3.13/tutorial/controlflow.html#default-argument-values"
source_license: "PSF-2.0 (Python Docs)"
edges:
  GOTCHA:
    - "[[python-3.13/gotcha-b006-mutable-default]]"
---

## Verified Idiom
Default optional containers to `None` and allocate a new container inside the function body.

<!-- ckl:verify -->
```python
def append_item[T](item: T, bucket: list[T] | None = None) -> list[T]:
    items = [] if bucket is None else bucket
    items.append(item)
    return items


first = append_item(1)
second = append_item(2)
assert first == [1]
assert second == [2]
```

## Links
- `GOTCHA`: [[python-3.13/gotcha-b006-mutable-default]]
