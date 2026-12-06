# CKL Lexicon Index (`index.md`)

> Auto-generated 1-line map for **Stage 1 Progressive Disclosure** (Karpathy LLM Wiki style).
> Sample cards below are `spec_example` reference entries (toolchain-verified; not yet passed through a live local-model CKD loop).

## python

| Card | Type | Provenance | Versions | Triggers | Est. Tok |
| :--- | :--- | :--- | :--- | :--- | :---: |
| [[python-3.13/delta-dtz003-utcnow]] — Replace datetime.utcnow() with timezone-aware datetime.now(UTC) | `Delta` | Spec Example (-> Tier 1) | `3.11..3.13` | `DTZ003`, `UP017` | ~127 |
| [[python-3.13/gotcha-b006-mutable-default]] — Mutable default argument shared across calls (B006) | `Gotcha` | Spec Example (-> Tier 1) | `3.8..3.13` | `B006` | ~113 |
| [[python-3.13/idiom-aware-utc-now]] — Canonical timezone-aware UTC timestamp helper | `Idiom` | Spec Example (-> Tier 2) | `3.11..3.13` | `DTZ003`, `UP017` | ~106 |
| [[python-3.13/idiom-none-sentinel-default]] — Use None sentinel for fresh container defaults (PEP 695) | `Idiom` | Spec Example (-> Tier 2) | `3.12..3.13` | `B006` | ~115 |
| [[python-3.13/symbol-datetime-now-utc]] — datetime.datetime.now(tz=datetime.UTC) signature | `Symbol` | Spec Example (-> Tier 1) | `3.11..3.13` | `UP017` | ~152 |

## rust

| Card | Type | Provenance | Versions | Triggers | Est. Tok |
| :--- | :--- | :--- | :--- | :--- | :---: |
| [[rust-2024/delta-unsafe-env-set-var]] — std::env::set_var and remove_var are unsafe in Rust 2024 | `Delta` | Spec Example (-> Tier 1) | `2024..2024` | `E0133` | ~175 |
| [[rust-2024/gotcha-e0382-use-after-move]] — Borrow or use of moved value (E0382) | `Gotcha` | Spec Example (-> Tier 1) | `2021..2024` | `E0382` | ~124 |
| [[rust-2024/idiom-borrow-str-slice]] — Borrow &str instead of taking owned String (fixes E0382 & clippy::ptr_arg) | `Idiom` | Spec Example (-> Tier 2) | `2021..2024` | `E0382`, `ptr_arg` | ~104 |
| [[rust-2024/idiom-command-scoped-env]] — For child processes only: pass env via safe Command::env | `Idiom` | Spec Example (-> Tier 2) | `2021..2024` | `E0133` | ~155 |
