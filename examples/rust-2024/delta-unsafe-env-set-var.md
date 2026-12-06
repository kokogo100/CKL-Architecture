---
id: rust-2024/delta-unsafe-env-set-var
title: "std::env::set_var and remove_var are unsafe in Rust 2024"
node_type: Delta
tier: spec_example
target_tier: tier1_mechanical
lang: rust
min_ver: "2024"
max_ver: "2024"
verified_compiler: "rustc 1.92.0 (edition 2024)"
verified_at: "2026-12-06"
status: active
trigger_codes:
  - E0133
aliases:
  - std::env::set_var
  - std::env::remove_var
  - call to unsafe function set_var
source_url: "https://doc.rust-lang.org/edition-guide/rust-2024/newly-unsafe-functions.html"
source_license: "MIT / Apache-2.0 (Rust Docs)"
edges:
  FIX_WITH:
    - "[[rust-2024/idiom-command-scoped-env]]"
---

## Delta Summary
In **Rust 2024**, `std::env::set_var` and `remove_var` are `unsafe fn` (`rustc` error `E0133`) because concurrent env mutation across threads can cause UB on some platforms (outside Windows).
- **Child process env:** use safe `Command::env` (see `FIX_WITH`).
- **In-process config:** pass a config struct/argument instead of mutating env; only wrap `unsafe { std::env::set_var(...) }` strictly before spawning any threads (with a `// SAFETY:` invariant).

## Avoid (Fails to Compile in Rust 2024)
<!-- ckl:expect-rustc=E0133 -->
```rust
fn main() {
    std::env::set_var("CKL_MODE", "demo");
}
```

## Links
- `FIX_WITH` *(child process only)*: [[rust-2024/idiom-command-scoped-env]]
