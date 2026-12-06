---
id: rust-2024/idiom-borrow-str-slice
title: "Borrow &str instead of taking owned String (fixes E0382 & clippy::ptr_arg)"
node_type: Idiom
tier: spec_example
target_tier: tier2_ckd_verified
lang: rust
min_ver: "2021"
max_ver: "2024"
verified_compiler: "rustc 1.92.0 (edition 2024)"
verified_at: "2026-12-06"
status: active
trigger_codes:
  - E0382
  - ptr_arg
aliases:
  - borrow str slice
  - avoid clone rust string
source_url: "https://rust-lang.github.io/rust-clippy/master/index.html#ptr_arg"
source_license: "MIT / Apache-2.0 (Rust / Clippy)"
edges:
  GOTCHA:
    - "[[rust-2024/gotcha-e0382-use-after-move]]"
---

## Verified Idiom
When a function only reads text, accept `&str` rather than `String` or `&String`. Callers keep ownership (no `E0382`, no `.clone()`).

<!-- ckl:verify -->
```rust
fn byte_len(s: &str) -> usize {
    s.len()
}

fn main() {
    let label = String::from("ckl");
    assert_eq!(byte_len(&label), 3);
    assert_eq!(label, "ckl");
}
```

## Links
- `GOTCHA`: [[rust-2024/gotcha-e0382-use-after-move]]
