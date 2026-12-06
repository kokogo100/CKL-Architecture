# 📚 CKL Architecture (Closed-Loop Knowledge Lexicon)

<p align="center">
  <strong>Boosting Local <code>Qwen4</code> Coding Accuracy via CKD-Distilled, Version-Locked Graph Language Lexicons</strong><br>
  <em>An Open Architectural Blueprint & Companion Extension to <a href="https://github.com/kokogo100/CKD-Architecture">CKD-Architecture</a> by <a href="https://axnli.com">AXNli Inc.</a></em>
</p>

<p align="center">
  <a href="./README.md"><img src="https://img.shields.io/badge/Language-English-0ea5e9?style=for-the-badge" alt="English"></a>
  <a href="./README.ko.md"><img src="https://img.shields.io/badge/언어-한국어_(Korean)-10b981?style=for-the-badge" alt="Korean"></a>
  <a href="https://github.com/kokogo100/CKD-Architecture"><img src="https://img.shields.io/badge/Built_on-CKD_Architecture-6366f1?style=for-the-badge" alt="Built on CKD Architecture"></a>
  <a href="./benchmarks/PROTOCOL.md"><img src="https://img.shields.io/badge/Status-Reference_Blueprint_v1.0_(Benchmarks_Pending)-f59e0b?style=for-the-badge" alt="Reference Blueprint v1.0"></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-64748b?style=for-the-badge" alt="MIT License"></a>
</p>

---

> 🇰🇷 **한국어 원문 문서는 [README.ko.md](./README.ko.md)에서 확인하실 수 있습니다.**

> [!IMPORTANT]
> **What This Repository Is — and What It Is Not**
> * **This is a reference "Build-Your-Own" architectural blueprint (`v1.0`) — not a rigid standard.** Treat the schema, graph edges, and scripts as one worked example, and adapt them freely to your own language stack and workflow.
> * **We intentionally do NOT distribute a giant pre-scraped language dictionary.** Language versions, libraries, and project stacks change every month—local DIY distillation keeps your skill aligned with your own stack and helps avoid third-party documentation redistribution issues.
> * **Epistemic Honesty:** All 9 sample Python 3.13 / Rust 2024 cards carry **`tier: spec_example`**—meaning their snippets are **machine-verified on real toolchains**, while they have **NOT** yet been run through a live local-model CKD holdout loop. End-to-end `Qwen4` benchmark comparisons against raw documentation RAG (`docs-mcp-server`) are **hypotheses pending local empirical measurement** (see [benchmarks/PROTOCOL.md](./benchmarks/PROTOCOL.md)).

---

## 1. Motivation: How Do We Level Up Local `Qwen4` Coding?

Open-weight local models took a major leap forward with Alibaba's release of **`Qwen/Qwen4-35B-A3B`** (Apache-2.0, December 4, 2026)—a Sparse Mixture-of-Experts model with **35B total parameters, only 3B active parameters per token**, and a native **1M-token context window**.

On consumer hardware (Mac unified memory, local GPUs), 3B active parameters deliver high token speed. In practice, beyond basic syntax (`for`, `if`, classes), two recurring failure modes frequently degrade small-active-parameter local coding output:

1. **Invented / Misremembered APIs:** Hallucinating non-existent method names, wrong parameter signatures, or outdated imports.
2. **Version Drift & Language Traps:** Emitting deprecated syntax (e.g., `datetime.datetime.utcnow()`, deprecated since Python 3.12, or safe `std::env::set_var()` calls that fail to compile in Rust 2024) and classic pitfalls (e.g., mutable default arguments `B006`, move errors `E0382`).

### Why Not Just Stuff Raw Docs into a 1M Context Window?

A fair question: *"If `Qwen4-35B-A3B` supports 1M tokens, why compress documentation at all?"*

1. **3B Active Parameter Signal-to-Noise Ratio (SNR):** Accepting 1M tokens does not mean 3B active parameters attend evenly across tens of thousands of tokens of verbose narrative prose, tutorials, and historical notes. A large portion of raw documentation covers foundational material the model already knows, diluting attention on the exact signature or breaking change that matters.
2. **Local Prefill & KV-Cache Latency:** On local unified-memory workstations, injecting large raw documentation chunks on every turn noticeably increases KV-cache pressure and time-to-first-token.
3. **Falsifiable Stance (Aligned with `benchmarks/PROTOCOL.md`):** This remains a **testable hypothesis**. For a given model and language pair, the CKL hypothesis is **rejected** if *any* of the following occur on a disjoint Holdout Evaluation Set: (a) `CKL (Arm B)` fails to outperform `docs-mcp-server` on **Pass@1+Hook** accuracy, (b) `CKL` fails to materially reduce injected tokens or wall-clock latency, or (c) gains on the distillation set collapse back to baseline on disjoint holdout tasks (overfitting).

---

## 2. Prior Art & Transparent Attribution

**`CKL` (Closed-Loop Knowledge Lexicon)** does not claim to invent graph memory, wikilink vaults, or linter rule catalogs. It synthesizes established open-source primitives with AXNli's prior **`CKD-Architecture`** into a single compiler-grounded distillation workflow:

| Upstream Work | License / Origin | What CKL Borrows (and Does Not Copy) |
| :--- | :--- | :--- |
| **[AXNli `CKD-Architecture`](https://github.com/kokogo100/CKD-Architecture)** | MIT (AXNli Inc.) | Air-gapped triadic role separation (`C` Architect, `A` Student/Maker, `B` Isolated Verifier) and Closed-Loop Knowledge Distillation. |
| **[`zzet/gortex`](https://github.com/zzet/gortex)** | Apache-2.0 | Inspiration for persistent node-and-edge graph compression for coding agents (**concept only; zero code copied**). |
| **Karpathy LLM Wiki & [`obsidianmd/obsidian-skills`](https://github.com/obsidianmd/obsidian-skills)** | Public pattern / MIT | Human-readable Markdown vault with a Stage-1 `index.md` map and `[[wikilinks]]`. |
| **[`ruff`](https://github.com/astral-sh/ruff), [`clippy`](https://github.com/rust-lang/rust-clippy), Python & Rust Docs** | MIT / Apache-2.0 / PSF-2.0 | Deterministic **Tier 1** primary sources (linter upgrade rules, `rustc --explain` error codes, official symbol specs)—covering a substantial share of language deltas, symbols, and compiler diagnostics without LLM generation. |
| **[`docs-mcp-server`](https://github.com/arabold/docs-mcp-server)** | MIT | Reference offline raw-documentation MCP baseline for head-to-head benchmarking. |

---

## 3. Core Architecture (Model-Agnostic Roles + 2026 Reference Profiles)

To keep the theory durable across future model generations, the core CKL specification is defined strictly by **functional roles**—never locked to a single vendor:

* **`Frontier Architect (C)`**: Designs card schemas, captures local failure clusters, and specifies minimal repair cards or revision instructions.
* **`Local Student (A)`**: The target local coding model being upgraded. Plays **three roles**: (1) real-world error generator (identifying *what actually needs a card*), (2) low-cost card drafter under `C`'s constraints, and (3) holdout test subject proving whether a card genuinely improves accuracy.
* **`Air-Gapped Frontier Verifier (B)` + Deterministic Toolchain Gate**: Runs in a **completely isolated session** with zero shared conversation history from `C`. Audits source fidelity, executes canonical code on the real target compiler/interpreter, and grades `A` on an **unseen isomorphic holdout problem `X'`**.

### Reference Model Profiles (December 2026 Example)

You do **not** need one specific paid provider. Pair any frontier models you already use (`Gemini 4 Neon`, `Claude Fable 5.2`, `Claude Opus 5.5`, etc.) with your local model (`Qwen4-35B-A3B`):

| Profile | `C` (Architect) | `B` (Air-Gapped Verifier) | `A` (Local Student) | Safeguard Requirement |
| :--- | :--- | :--- | :--- | :--- |
| **Profile 1: Cross-Vendor Air-Gap *(Recommended)*** | e.g., `Gemini 4 Neon` *(or `Claude Fable 5.2`)* | e.g., `Claude Fable 5.2 / Opus 5.5` *(or `Gemini 4 Neon`)* | `Qwen4-35B-A3B` (local) | Reduces single-vendor correlated blind-spot risk + Deterministic Toolchain Gate. |
| **Profile 2: Single-Frontier Practical** | e.g., `Claude Fable 5.2 / Opus 5.5` *(or `Gemini 4 Neon`)* | Same frontier family in a **strictly isolated fresh context** | `Qwen4-35B-A3B` (local) | **Mandatory Deterministic Toolchain Gate** (`python -W error`, `ruff`, `rustc --edition 2024`, `clippy`) + Holdout Transfer Test `X'` (can be wired into triadic orchestrators such as **Herdr CKD**). |

> **Cost-Control Principle (Do Not Distill Everything):** Mechanical rules (`ruff`, `clippy`, `rustc --explain`, official symbol indices) are extracted directly by scripts at **0 LLM tokens**. Frontier models (`C`, `B`) are invoked **only on-demand when `A` fails**—amortizing small one-time distillation costs across unlimited offline local reuse.

---

## 4. Two-Tier Provenance & The 4-Node × 4-Edge Graph

### 4.1 Strict Epistemic Separation: Card Fidelity ≠ Zero AI Error

A common mistake in AI tooling is claiming "0% hallucination." CKL explicitly separates two distinct properties:

| Provenance Tier | How Cards Are Produced | What Is Guaranteed | What Remains Empirical |
| :--- | :--- | :--- | :--- |
| **`tier1_mechanical`** | Scripts extract directly from official symbol indices, `ruff`, `clippy`, and `rustc --explain`. | **Source-Faithful Card:** Card facts match the primary compiler/linter/doc source verbatim. | Whether the local model *follows* the card accurately is measured by benchmark, never assumed 100%. |
| **`tier2_ckd_verified`** | Distilled via CKD (`C → A → B`) for scattered language pitfalls and canonical snippets. | **Execution-Gated Card:** Explicit `source_url` + `source_license`, snippet passes target compiler/interpreter (`exit 0`), and passes Holdout Transfer Test `X'`. | Long-term freshness is maintained by automated re-execution on toolchain upgrades (`STALE` quarantine on failure). |
| **`spec_example`** | Hand-authored illustrative cards bundled with the spec (`target_tier` records which production tier they model). | **Toolchain-Verified Sample:** Code blocks compile/execute on the named local toolchain. | Not produced by a live extraction pipeline or tested in a local-model CKD holdout loop yet. |

### 4.2 Graph Topology: 4 Atomic Nodes × 4 Directed Edges

```mermaid
flowchart LR
    Delta["Delta Card<br/>(Deprecated / Breaking Change)<br/>e.g. DTZ003, Rust 2024 set_var"] -->|"REPLACED_BY"| Symbol["Symbol Card<br/>(Exact Signature & Import)<br/>e.g. datetime.now(UTC)"]
    Delta -->|"FIX_WITH"| Idiom["Idiom Card<br/>(Verified Minimal Snippet)<br/>Executed on Target Toolchain"]
    Symbol -->|"GOTCHA"| Gotcha["Gotcha Card<br/>(Compiler Error / Pitfall)<br/>e.g. B006, E0382"]
    Gotcha -->|"FIX_WITH"| Idiom
    Idiom -->|"REQUIRES"| Symbol
```

* **Mandatory Version Envelope (Hard Rule):** Every card MUST declare `lang`, `min_ver`, `max_ver`, `verified_compiler`, and `verified_at`. Versionless cards are rejected by the pack compiler because stale advice is worse than no advice.
* **Dual Storage Format:** Human-readable Obsidian / LLM-Wiki Markdown (`examples/index.md` + `[[wikilinks]]`) compiled deterministically into a zero-GPU, single-file **SQLite FTS5 + edge graph pack** (`ckl_pack.sqlite`).
* **Anti-Bloat Budget Caps (Design Targets):**
  * **Per-card limit:** `<= 250 est. tokens`
  * **Default graph traversal:** `1-Hop` maximum
  * **Per-lookup injection cap:** `<= 3–5 cards` and `<= 800 est. tokens` total

---

## 5. Dual-Trigger Retrieval & The 5-Step Closed Loop

Two subtle failures can defeat naive dictionary skills:
1. **Retrieval Blindness ("Unknown Unknowns"):** If the local student (`A`) confidently writes deprecated syntax, it never thinks to search the dictionary.
2. **One-Way Pipeline Decay:** If cards are never revised when the local model still fails after reading them, the system is not truly closed-loop.

CKL resolves both with **Dual-Trigger Retrieval** and a **5-Step Closed-Loop Lifecycle**:

```mermaid
flowchart TD
    S1["Step 1: Mechanical Base (Tier 1, 0 LLM Tokens)<br/>Extract ruff / clippy / rustc / symbol indices"] --> Vault["Version-Scoped CKL Pack<br/>(Markdown [[wikilinks]] + SQLite FTS5)"]
    Vault --> Run["Local Student A<br/>1. Pre-Lookup (Stage-1 Index -> 1-Hop <= 800 tok)<br/>2. Post-Gen Compiler/Linter Auto-Hook (ruff/rustc code -> Auto-Inject)"]
    Run --> Gate{"Real Toolchain Check<br/>(python / ruff / rustc / clippy)"}
    Gate -->|"PASS"| Done["Verified Local Output"]
    Gate -->|"FAIL (New Miss or Card Failed to Help)"| S2["Step 2 & 5: Capture Failure Trace<br/>Route Miss or Card-Ineffectiveness Back to C"]
    S2 --> S3["Step 3: Frontier Architect C<br/>Specify New Card OR Revise/Split Existing Card + Aliases"]
    S3 --> Draft["A Drafts Compact Card (<= 250 tok)"]
    Draft --> S4["Step 4: Air-Gapped Verifier B + Toolchain Gate<br/>1. Source Check  2. Run Snippet  3. Holdout Isomorphic Test X' on A"]
    S4 -->|"REJECT"| S3
    S4 -->|"PASS (Promote Active)"| Vault
```

1. **Step 1 — Mechanical Base (`Tier 1`, 0 LLM Tokens):** Harvest official symbols, `ruff`, `clippy`, and `rustc --explain` deterministically.
2. **Step 2 — Miss-Triggered Capture (`A`):** Only capture errors that local `A` actually commits (either proactively on an evaluation set or during daily work).
3. **Step 3 — Frontier Distillation (`C` → `A`):** `C` defines the atomic card scope; `A` (or `C`) drafts a `<= 250 token` card with explicit `min_ver..max_ver` and `[[wikilinks]]`.
4. **Step 4 — Air-Gapped Verification & Holdout Transfer (`B` + Toolchain Gate):**
   * `B` verifies card fidelity against primary sources in an isolated context.
   * The canonical snippet executes on the real toolchain (`python -W error`, `ruff`, `rustc --edition 2024 -D warnings`).
   * **Anti-Overfitting Rule:** `B` tests `A` on an **unseen isomorphic variant `X'`** (different variable names and scenario, same underlying concept)—never the exact prompt used to create the card.
5. **Step 5 — Runtime Failure Feedback (`A` → `C` Revision Loop):**
   * **Dual-Trigger Runtime:** Even if `A` skips pre-lookup, any compiler/linter error code (`DTZ003`, `B006`, `E0133`, `E0382`) automatically triggers CKL injection of the linked `FIX_WITH` card.
   * **Closing the Loop:** If `A` *still* fails after receiving an active CKL card—or fails to trigger a relevant card due to missing aliases—the failure trace automatically loops back to `C` to add aliases/triggers, split the card, or strengthen the idiom, then re-clears Step 4.

---

## 6. Runnable Reference Demo (Verified on Python 3.13 & Rust 2024)

This repository includes **9 interlinked `spec_example` cards** (5 Python 3.13 + 4 Rust 2024, 12 directed edges, 0 dangling links) plus two zero-dependency Python standard-library scripts so you can test the CKL schema and compiler locally:

```text
CKL-Architecture/
├── README.md                  # English architecture paper (this file)
├── README.ko.md               # Korean architecture paper
├── spec/CARD_SCHEMA.md        # Reference schema, provenance tiers, 5-step loop
├── benchmarks/PROTOCOL.md     # Falsifiable benchmark protocol (vs. docs-mcp-server)
├── examples/
│   ├── index.md               # Auto-generated Stage-1 index (LLM Wiki style)
│   ├── python-3.13/           # 5 verified Python 3.13 cards (Symbol, Delta, Gotcha, Idiom)
│   └── rust-2024/             # 4 verified Rust 2024 cards (Delta, Gotcha, Idiom)
└── scripts/
    ├── build_ckl_demo.py      # Validator + index.md generator + SQLite FTS5 pack + ruff extractor
    └── verify_examples.py     # Executes every positive & negative card snippet on real toolchains
```

### Quickstart

```bash
# 1. Validate all cards (schema, version envelope, token cap, 0 dangling links)
#    and compile the offline SQLite FTS5 + directed-edge pack
python scripts/build_ckl_demo.py build

# 2. Execute EVERY sample card snippet against real Python 3.13, ruff, and rustc --edition 2024
#    (verifies both that canonical fixes pass AND anti-patterns trigger the claimed error codes)
python scripts/verify_examples.py

# 3. Simulate a Post-Generation Linter Auto-Hook (DTZ003 -> 1-hop FIX_WITH cards)
python scripts/build_ckl_demo.py query --trigger DTZ003 --lang python --ver 3.13

# 4. Simulate a Rust 2024 Compiler Auto-Hook (E0133 unsafe set_var -> child-process Command::env)
python scripts/build_ckl_demo.py query --trigger E0133 --lang rust --ver 2024

# 5. Live Tier 1 Mechanical Extraction directly from local ruff (0 LLM tokens)
python scripts/build_ckl_demo.py extract-ruff UP017
```

### Verified Toolchain Output (Snapshot: `2026-12-06`)

All 9 sample cards were verified locally with **`Python 3.13.14`**, **`ruff 0.12.1`**, and **`rustc 1.92.0 (edition 2024)`**:

* `9 / 9` card checks passed (`5` canonical fixes passed `python -W error` + `ruff` clean or `rustc --edition 2024 -D warnings` + binary execution; `4` anti-patterns confirmed to trigger exact claimed codes `DTZ003`, `B006`, `E0133`, `E0382`).
* `build_ckl_demo.py query --trigger DTZ003 --lang python --ver 3.13` returned **3 linked cards (`~385 est. tokens`, 1-hop)** well under the `800`-token lookup budget cap.
* `build_ckl_demo.py query --trigger E0133 --lang rust --ver 2024` returned **2 linked cards (`~330 est. tokens`, 1-hop)**, with `Command::env` explicitly scoped to child-process environments only.

---

## 7. Build Your Own `Qwen4` Skill (4-Step DIY Guide)

1. **Pick One Language & Exact Version First:** Start small (e.g., `Python 3.13` or `Rust 2024`). Do not try to scrape 10 languages at once.
2. **Generate Your Mechanical Tier 1 Base (0 LLM Tokens):** Run `ruff rule`, `clippy`, `rustc --explain`, or your language's official symbol index to populate baseline `Delta` / `Gotcha` / `Symbol` cards.
3. **Baseline Your Local `Qwen4` First:** Connect an offline raw-docs baseline (such as `docs-mcp-server`) or run your real coding tasks with `Qwen4-35B-A3B` and **log actual failures**.
4. **Distill Only Real Misses with CKD:** Feed only those misses into your chosen CKD loop (`C/B = Gemini 4 Neon / Claude Fable 5.2 / Opus 5.5`, `A = Qwen4-35B-A3B` + real compiler/linter gate), verify via unseen isomorphic transfer tests, and compile into your offline SQLite FTS5 skill pack.

> **Applies to Other Open-Source & Open-Weight AI Models Too:** Although this blueprint uses the newly released `Qwen4-35B-A3B` as its concrete December 2026 example, CKL is a model-agnostic tooling approach. You can apply the exact same graph lexicon workflow as a lightweight tool alongside **other open-source or open-weight local models** (such as Llama, DeepSeek, Gemma, or Mistral families) to help raise their practical coding reliability step by step.

---

## 8. Roadmap & Falsifiable Verification

* **`v1.0` (Current):** Open reference architecture blueprint, reference card schema, 9 toolchain-verified Python 3.13 / Rust 2024 sample cards, zero-dependency pack compiler & verifier scripts, and falsifiable benchmark protocol.
* **`v1.1` (Planned Empirical Update):** Head-to-head local benchmark comparing `Baseline 0 (No Docs)` vs. `Baseline 1 (docs-mcp-server)` vs. `CKL` on **`Qwen4-35B-A3B`** with full Pass@1, Pass@1+Hook, token count, latency, and API cost disclosures.

---

## 9. Citation, Contact & License

If you build on **CKL Architecture**, please reference both `CKL` and its parent `CKD` theory:

```bibtex
@misc{axnli2026ckl,
  title  = {{CKL} Architecture: Closed-Loop Knowledge Lexicons for Boosting Local {Qwen4} Coding Accuracy via {CKD} Distillation},
  author = {{AXNli Inc.}},
  year   = {2026},
  url    = {https://github.com/kokogo100/CKL-Architecture}
}
```

* **Originated by:** **[AXNli Inc.](https://axnli.com)** (`axnli2026@gmail.com`)
* **Related AXNli Architectures:** [`CKN`](https://github.com/kokogo100/CKN-Architecture) · [`CKD`](https://github.com/kokogo100/CKD-Architecture) · [`CKS`](https://github.com/kokogo100/CKS-Architecture) · [`CKU`](https://github.com/kokogo100/CKU-Architecture) · [`CKP`](https://github.com/kokogo100/CKP-Architecture) · [`OSH`](https://github.com/kokogo100/OSH-Architecture)
* **License:** [MIT License](./LICENSE) (© 2026 AXNli Inc.)
