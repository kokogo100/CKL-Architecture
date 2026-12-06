# CKL Reference Card Schema (`v1.0`)

This document describes a **reference** Markdown card layout, provenance tiers, version envelope, directed graph edges, budget caps, and 5-step closed-loop revision lifecycle for **CKL (Closed-Loop Knowledge Lexicon)**. Treat it as a starting template and adapt fields freely to your own local stack.

---

## 1. Design Principle: Two-Layer Representation

Every CKL lexicon maintains two synchronized forms:

1. **Human-Readable Source Vault (`examples/` / Markdown + `[[wikilinks]]`)**
   - Plain Markdown files with YAML frontmatter, compatible with Obsidian and Karpathy's LLM Wiki pattern (`index.md` + linked atomic notes).
2. **Compiled Runtime Pack (`ckl_pack.sqlite`)**
   - A single, zero-GPU, offline **SQLite FTS5 + directed edge table** compiled deterministically from the Markdown source vault for fast local lookup by MCP servers, CLI tools, or agent `SKILL.md` harnesses (exact lookup latency is measured per hardware environment in benchmarks).

---

## 2. Node Types (4 Atomic Card Kinds)

Every card MUST declare exactly one `node_type`:

| `node_type` | Purpose | Typical Provenance |
| :--- | :--- | :--- |
| `Symbol` | Exact API signature, module path, parameters, and return type | **Tier 1** (Official index / AST / `rustdoc JSON`) |
| `Delta` | Deprecated/breaking syntax replaced by a newer version idiom | **Tier 1** (`ruff` UP/DTZ rules, Rust edition/deprecation notices) |
| `Gotcha` | Frequent compiler/runtime error or language pitfall | **Tier 1** (`rustc --explain`, `clippy`, `ruff` bugbear) or **Tier 2** (Cited curation) |
| `Idiom` | Minimal, compiler/interpreter-verified canonical solution snippet | **Tier 2** (CKD-distilled + executed against target toolchain) |

---

## 3. Provenance Tiers (Strict Epistemic Separation)

CKL separates **source fidelity of the card** from **runtime error rate of the local model**:

- **`tier1_mechanical` (Source-Faithful Extraction)**
  - Extracted mechanically by scripts from official symbol indices, compiler diagnostics (`rustc --explain`), or open-source linter rule catalogs (`ruff`, `clippy`).
  - Zero LLM freehand paraphrasing of facts; fidelity means the card matches its primary source.
- **`tier2_ckd_verified` (CKD-Distilled & Execution-Gated)**
  - Authored or distilled through the live CKD loop (`C` Architect → `A` Local Student → `B` Air-Gapped Verifier + Deterministic Toolchain Gate).
  - **Mandatory Gates:**
    1. Explicit `source_url` and `source_license`.
    2. Runnable canonical snippet passes the exact target toolchain (`exit code 0`, zero warnings on strict check).
    3. **Holdout Isomorphic Transfer Test:** `B` tests `A` on an *unseen isomorphic variant* of the triggering failure (not the exact training prompt) to prove generalization without answer leakage.
- **`spec_example` (Illustrative Reference Card — Toolchain-Verified Only)**
  - Hand-authored sample cards distributed with the specification solely to illustrate the schema and graph links.
  - Code snippets are verified against the real compiler/interpreter, but the card has **NOT** yet been produced by an automated Tier 1 pipeline or passed through a live local-model CKD holdout transfer loop. Cards using `tier: spec_example` SHOULD record `target_tier` (`tier1_mechanical` or `tier2_ckd_verified`) to indicate which production tier they illustrate.

---

## 4. Mandatory Frontmatter Schema

Every card MUST begin with YAML frontmatter containing all required fields. **Cards missing version fields or provenance metadata MUST be rejected by the pack compiler.**

```yaml
---
id: python-3.13/delta-dtz003-utcnow        # Unique path-style ID (no .md)
title: "Replace datetime.utcnow() with timezone-aware datetime.now(UTC)"
node_type: Delta                           # Symbol | Delta | Gotcha | Idiom
tier: tier1_mechanical                     # tier1_mechanical | tier2_ckd_verified | spec_example
target_tier: tier1_mechanical              # Optional (used when tier == spec_example)
lang: python                               # Language identifier
min_ver: "3.11"                            # Minimum applicable language/edition version
max_ver: "3.13"                            # Maximum verified language/edition version
verified_compiler: "Python 3.13.14; ruff 0.12.1"
verified_at: "2026-12-06"                  # ISO-8601 date of last passing verification
status: active                             # active | stale | deprecated
trigger_codes:                             # Optional linter/compiler error codes for auto-hook
  - DTZ003
  - UP017
aliases:                                   # Deprecated names, common wrong symbols, symptoms
  - datetime.utcnow
  - naive utc timestamp
source_url: "https://docs.astral.sh/ruff/rules/call-datetime-utcnow/"
source_license: "MIT (ruff) / PSF-2.0 (Python Docs)"
edges:
  REPLACED_BY:
    - "[[python-3.13/symbol-datetime-now-utc]]"
  FIX_WITH:
    - "[[python-3.13/idiom-aware-utc-now]]"
---
```

---

## 5. Directed Edge Types (4 Allowed Graph Links)

Only four directed edge labels are permitted in `edges` (and referenced via `[[id]]` wikilinks):

| Edge Label | Meaning | Example |
| :--- | :--- | :--- |
| `REPLACED_BY` | Deprecated/old symbol or pattern → modern replacement | `Delta -> Symbol` |
| `REQUIRES` | Symbol or idiom requires another import, trait, feature, or symbol | `Idiom -> Symbol` |
| `GOTCHA` | Symbol or idiom has a high-frequency pitfall or compiler error | `Symbol -> Gotcha` |
| `FIX_WITH` | Pitfall, breaking change, or compiler error → verified minimal fix | `Gotcha -> Idiom` |

**Referential Integrity Rule:** The pack compiler MUST fail if any `[[target-id]]` does not resolve to an existing `active` card in the vault.

---

## 6. Hard Token & Traversal Budget Caps (Anti-Bloat Rules)

To prevent graph traversal from silently inflating context larger than raw documentation:

1. **Per-Card Cap:** `<= 250 tokens` (approximate heuristic: `<= 1,000` non-frontmatter characters or `<= 200` words). Cards exceeding the cap MUST be split into atomic nodes.
2. **Default Traversal Depth:** **`1-Hop` maximum** by default. Deep multi-hop chaining is disabled unless explicitly requested.
3. **Per-Lookup Injection Cap:** Maximum **`3 to 5 cards`** totaling **`<= 800 tokens`** per agent lookup.
4. **Two-Stage Progressive Disclosure:** Agents inspect lightweight 1-line entries (`index.md` or FTS5 header hits) first, and open full card bodies only for selected IDs.

---

## 7. Version Scoping & Stale Quarantine

- **Runtime Version Filtering:** Before returning cards, the local harness detects project versions (`pyproject.toml`, `Cargo.toml`, `python --version`, `rustc --version`) and queries only cards where `min_ver <= target_ver <= max_ver` and `status == 'active'`.
- **Automated Revalidation on Upgrade:** When the local toolchain upgrades, a deterministic verifier re-executes every `tier2_ckd_verified` snippet. Any card whose snippet fails is automatically transitioned to `status: stale` and excluded from runtime injection until re-distilled.

---

## 8. The 5-Step Closed-Loop Revision Lifecycle

A lexicon is only **Closed-Loop (`CKL`)** when runtime failures feed back into card improvement:

1. **Step 1 — Mechanical Base (`Tier 1`, 0 LLM Tokens):** Extract official symbols, linter rules (`ruff`, `clippy`), and compiler error explanations (`rustc --explain`).
2. **Step 2 — Miss-Triggered Capture (`A`):** When the local student model (`A`) fails a coding task or triggers a compiler/linter error, capture the exact error code and minimal repro.
3. **Step 3 — Frontier Distillation (`C` → `A`):** Only for captured misses, `C` specifies an atomic card (or `A` drafts it under `C`'s constraints) within the `<= 250 token` cap.
4. **Step 4 — Air-Gapped Verification & Holdout Transfer (`B` + Toolchain Gate):** `B` (fresh isolated context, zero shared history with `C`) checks source alignment, runs the snippet on the real compiler/interpreter, and tests `A` on an **unseen isomorphic variant `X'`**. Only passing cards enter `status: active`.
5. **Step 5 — Runtime Failure Feedback (`A` → `C` Revision Loop):** If `A` later fails a task **even after an active CKL card was retrieved**, or fails to retrieve an existing relevant card, the miss trace is logged and automatically routed back to `C` to:
   - add missing `aliases` or `trigger_codes` (fixing retrieval blindness),
   - split an overly dense card, or
   - refine the `FIX_WITH` idiom and re-submit through Step 4 (`B` + Holdout Transfer).
