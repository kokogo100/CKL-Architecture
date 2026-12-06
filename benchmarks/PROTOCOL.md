# CKL Falsifiable Benchmark Protocol (`v1.0`)

> **Status:** Protocol Specification Only — **Empirical benchmark runs have NOT yet been executed.**  
> All token-reduction and accuracy-improvement expectations stated in `CKL-Architecture` are **hypotheses** until measured under this protocol. Measured results will be appended in `v1.1` once local runs complete.

---

## 1. Objective

Test whether injecting a **CKL Graph Language Lexicon** improves local coding accuracy and end-to-end latency on a small-active-parameter open model (reference target: **`Qwen4-35B-A3B`**, Apache-2.0, 3B active parameters per token) compared against:

1. **Baseline 0 (No External Docs):** Local model alone, no retrieval, no post-generation error hook.
2. **Baseline 1 (Raw Documentation RAG — `docs-mcp-server`):** Standard offline documentation lookup returning full/chunked official docs.
3. **Experimental Arm A (`CKL` Pre-Lookup Only):** Local model queries CKL SQLite FTS5 pack (`<= 800 tokens`, 1-hop cap) before coding.
4. **Experimental Arm B (`CKL` Dual-Trigger: Pre-Lookup + Compiler/Linter Auto-Hook):** Local model uses CKL pre-lookup, and any `ruff` / `rustc` / `clippy` error code automatically injects the matching CKL `FIX_WITH` / `REPLACED_BY` card for a bounded repair turn (max 1–2 repair turns).

---

## 2. Benchmark Suite Design (Anti-Leakage Rules)

To avoid "teaching to the test":

1. **Disjoint Holdout Split:** Tasks used to discover misses and distill Tier 2 cards (**Distillation Set**) MUST be strictly separate from tasks used to report scores (**Holdout Evaluation Set**).
2. **Isomorphic Concept Coverage:** Holdout tasks test the *same underlying version changes, API signatures, and language pitfalls* in new variable names, new domains, and combined multi-step scenarios.
3. **Deterministic Grading Only:** Every task is graded automatically by real toolchains (`pytest` + `python 3.13` + `ruff check --target-version py313`, or `cargo test` + `rustc --edition 2024` + `clippy`), never by LLM vibes alone.
4. **Fixed Environment Disclosure:** Every published benchmark report MUST disclose:
   - exact local model checkpoint & quantization (e.g., Q4_K_M / MLX / FP8),
   - inference runtime (`llama.cpp`, `mlx-lm`, `vLLM`),
   - hardware & unified memory/VRAM spec,
   - exact language/compiler/linter versions,
   - exact `docs-mcp-server` index snapshot date and CKL pack card count.

---

## 3. Required Metrics

| Metric | Definition | Why It Matters |
| :--- | :--- | :--- |
| **Pass@1 (Zero-Repair)** | % of holdout tasks passing tests + zero deprecation/linter errors on first generation | Measures proactive accuracy gain |
| **Pass@1+Hook (Bounded Repair)** | % passing after at most 1 compiler/linter-triggered CKL repair turn | Measures Dual-Trigger effectiveness |
| **Deprecated / Invented API Rate** | % of outputs containing non-existent symbols or deprecated idioms | Directly tests the two main local-model coding failure modes |
| **Mean Injected Tokens / Task** | Average documentation/card tokens inserted into prompt context | Directly tests the compression hypothesis |
| **Prefill & End-to-End Latency (s)** | Wall-clock time from prompt to verified passing code on local hardware | Tests whether compression beats 1M-context raw docs in real local speed |
| **Distillation Cost (USD)** | Total frontier API cost spent distilling Tier 2 cards | Tests real-world cost amortization |

---

## 4. Explicit Falsification Criteria

The `CKL-Architecture` hypothesis is **falsified (rejected)** for a given model/language pair if any of the following hold on the Holdout Evaluation Set:

1. **No Accuracy Gain:** `CKL (Arm B)` fails to outperform `Baseline 1 (docs-mcp-server)` on **Pass@1+Hook** (or increases error rate due to card omissions/retrieval misses).
2. **No Efficiency Gain:** `CKL` does not materially reduce mean injected tokens or wall-clock end-to-end latency compared to `Baseline 1`.
3. **Overfitting Collapse:** Accuracy rises on the Distillation Set but drops back to `Baseline 0` on the disjoint Holdout Evaluation Set (proving cards merely memorized answers).

---

## 5. Results Table (Pending Local Measurement — `v1.1`)

| Arm | Language | Model | Pass@1 | Pass@1+Hook | Mean Injected Tokens | Median Latency (s) | Status |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| Baseline 0 (No Docs) | Python 3.13 | `Qwen4-35B-A3B` | *TBD* | *TBD* | `0` | *TBD* | Pending |
| Baseline 1 (`docs-mcp-server`) | Python 3.13 | `Qwen4-35B-A3B` | *TBD* | *TBD* | *TBD* | *TBD* | Pending |
| CKL Arm A (Pre-Lookup) | Python 3.13 | `Qwen4-35B-A3B` | *TBD* | *TBD* | *TBD* | *TBD* | Pending |
| CKL Arm B (Dual-Trigger) | Python 3.13 | `Qwen4-35B-A3B` | *TBD* | *TBD* | *TBD* | *TBD* | Pending |
| Baseline 0 (No Docs) | Rust 2024 | `Qwen4-35B-A3B` | *TBD* | *TBD* | `0` | *TBD* | Pending |
| Baseline 1 (`docs-mcp-server`) | Rust 2024 | `Qwen4-35B-A3B` | *TBD* | *TBD* | *TBD* | *TBD* | Pending |
| CKL Arm B (Dual-Trigger) | Rust 2024 | `Qwen4-35B-A3B` | *TBD* | *TBD* | *TBD* | *TBD* | Pending |
