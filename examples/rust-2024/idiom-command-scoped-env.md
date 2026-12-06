---
id: rust-2024/idiom-command-scoped-env
title: "For child processes only: pass env via safe Command::env"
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
  - E0133
aliases:
  - Command::env child process env
  - rust 2024 set_var child process
source_url: "https://doc.rust-lang.org/std/process/struct.Command.html#method.env"
source_license: "MIT / Apache-2.0 (Rust Docs)"
edges:
  GOTCHA:
    - "[[rust-2024/delta-unsafe-env-set-var]]"
---

## Scope & Verified Idiom
**Applies only when configuring a spawned child process** (do NOT substitute for in-process settings—pass explicit config arguments or use single-threaded `unsafe { set_var(...) }` before threads start).

<!-- ckl:verify -->
```rust
use std::ffi::OsStr;
use std::process::Command;

fn main() {
    let mut cmd = Command::new("worker");
    cmd.env("CKL_MODE", "strict");

    let envs: Vec<(&OsStr, Option<&OsStr>)> = cmd.get_envs().collect();
    assert_eq!(envs, vec![(OsStr::new("CKL_MODE"), Some(OsStr::new("strict")))]);
}
```

## Links
- `GOTCHA`: [[rust-2024/delta-unsafe-env-set-var]]
