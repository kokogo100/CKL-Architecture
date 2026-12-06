---
id: rust-2024/gotcha-e0382-use-after-move
title: "Borrow or use of moved value (E0382)"
node_type: Gotcha
tier: spec_example
target_tier: tier1_mechanical
lang: rust
min_ver: "2021"
max_ver: "2024"
verified_compiler: "rustc 1.92.0 (edition 2024)"
verified_at: "2026-12-06"
status: active
trigger_codes:
  - E0382
aliases:
  - borrow of moved value
  - value used here after move
  - rust move ownership error
source_url: "https://doc.rust-lang.org/error_codes/E0382.html"
source_license: "MIT / Apache-2.0 (Rust Docs)"
edges:
  FIX_WITH:
    - "[[rust-2024/idiom-borrow-str-slice]]"
---

## Compiler Rule (`rustc --explain E0382`)
Passing a non-`Copy` owned value (such as `String` or `Vec<T>`) by value moves ownership into the callee. Subsequent reads of the original binding fail with `E0382`.

## Avoid (Moves Ownership)
<!-- ckl:expect-rustc=E0382 -->
```rust
fn byte_len(s: String) -> usize {
    s.len()
}

fn main() {
    let label = String::from("ckl");
    let _n = byte_len(label);
    println!("{label}");
}
```

## Links
- `FIX_WITH`: [[rust-2024/idiom-borrow-str-slice]]
