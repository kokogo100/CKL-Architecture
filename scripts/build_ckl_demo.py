#!/usr/bin/env python3
"""Minimal CKL (Closed-Loop Knowledge Lexicon) demo compiler and query CLI.

Zero external Python dependencies (standard library only, Python 3.11+).
Capabilities:
  1. build        Validate CKL Markdown cards, generate examples/index.md,
                  and compile a version-scoped SQLite FTS5 + directed-edge pack.
  2. query        Run 1-hop version-scoped lookup by --trigger code or --text
                  while enforcing the <= 800-token injection budget cap.
  3. extract-ruff Mechanically extract a Tier 1 card skeleton directly from
                  local `ruff rule <CODE> --output-format json` (0 LLM tokens).
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sqlite3
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

ALLOWED_NODE_TYPES = {"Symbol", "Delta", "Gotcha", "Idiom"}
ALLOWED_TIERS = {"tier1_mechanical", "tier2_ckd_verified", "spec_example"}
ALLOWED_TARGET_TIERS = {"tier1_mechanical", "tier2_ckd_verified"}
ALLOWED_STATUSES = {"active", "stale", "deprecated"}
ALLOWED_EDGES = {"REPLACED_BY", "REQUIRES", "GOTCHA", "FIX_WITH"}
REQUIRED_SCALARS = {
    "id",
    "title",
    "node_type",
    "tier",
    "lang",
    "min_ver",
    "max_ver",
    "verified_compiler",
    "verified_at",
    "status",
    "source_url",
    "source_license",
}
PER_CARD_TOKEN_CAP = 250
LOOKUP_TOKEN_CAP = 800
WIKILINK_RE = re.compile(r"\[\[([^\[\]]+)\]\]")


@dataclass
class Card:
    card_id: str
    title: str
    node_type: str
    tier: str
    target_tier: str
    lang: str
    min_ver: str
    max_ver: str
    verified_compiler: str
    verified_at: str
    status: str
    source_url: str
    source_license: str
    path: Path
    body: str
    trigger_codes: list[str] = field(default_factory=list)
    aliases: list[str] = field(default_factory=list)
    edges: dict[str, list[str]] = field(default_factory=dict)

    @property
    def est_tokens(self) -> int:
        # Conservative approximation for ASCII/code text (~4 chars/token)
        return math.ceil(len(self.body.strip()) / 4)


def parse_version_tuple(raw: str) -> tuple[int, ...]:
    nums = [int(p) for p in re.findall(r"\d+", raw)]
    return tuple(nums) if nums else (0,)


def version_in_range(target: str, min_ver: str, max_ver: str) -> bool:
    t = parse_version_tuple(target)
    lo = parse_version_tuple(min_ver)
    hi = parse_version_tuple(max_ver)
    width = max(len(t), len(lo), len(hi))
    t_pad = t + (0,) * (width - len(t))
    lo_pad = lo + (0,) * (width - len(lo))
    hi_pad = hi + (0,) * (width - len(hi))
    return lo_pad <= t_pad <= hi_pad


def strip_quotes(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
        return value[1:-1]
    return value


def parse_frontmatter(text: str, path: Path) -> tuple[dict[str, object], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError(f"{path}: missing opening '---' YAML frontmatter")
    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        raise ValueError(f"{path}: missing closing '---' YAML frontmatter")

    meta: dict[str, object] = {}
    current_list_key: str | None = None
    in_edges = False
    current_edge: str | None = None

    for raw_line in lines[1:end_idx]:
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        stripped = raw_line.strip()

        if indent == 0:
            in_edges = False
            current_edge = None
            current_list_key = None
            key, sep, val = stripped.partition(":")
            if not sep:
                raise ValueError(f"{path}: malformed frontmatter line: {raw_line!r}")
            key = key.strip()
            val = val.strip()
            if key == "edges":
                in_edges = val == ""
                meta["edges"] = {}
            elif val == "":
                current_list_key = key
                meta[key] = []
            else:
                meta[key] = strip_quotes(val)
        elif in_edges and indent == 2 and stripped.endswith(":"):
            current_edge = stripped[:-1].strip()
            edges_dict = meta.setdefault("edges", {})
            assert isinstance(edges_dict, dict)
            edges_dict[current_edge] = []
        elif in_edges and indent >= 4 and stripped.startswith("- "):
            if current_edge is None:
                raise ValueError(f"{path}: edge item without label: {raw_line!r}")
            item = strip_quotes(stripped[2:].strip())
            match = WIKILINK_RE.search(item)
            target = match.group(1).strip() if match else item
            edges_dict = meta["edges"]
            assert isinstance(edges_dict, dict)
            edges_dict[current_edge].append(target)
        elif current_list_key is not None and stripped.startswith("- "):
            target_list = meta[current_list_key]
            assert isinstance(target_list, list)
            target_list.append(strip_quotes(stripped[2:].strip()))
        else:
            raise ValueError(f"{path}: unsupported YAML structure: {raw_line!r}")

    body = "\n".join(lines[end_idx + 1 :]).strip()
    return meta, body


def load_cards(examples_dir: Path) -> list[Card]:
    cards: list[Card] = []
    errors: list[str] = []

    for md_path in sorted(examples_dir.rglob("*.md")):
        if md_path.name.lower() == "index.md":
            continue
        try:
            meta, body = parse_frontmatter(md_path.read_text(encoding="utf-8"), md_path)
        except ValueError as exc:
            errors.append(str(exc))
            continue

        missing = sorted(k for k in REQUIRED_SCALARS if not meta.get(k))
        if missing:
            errors.append(f"{md_path}: missing required fields: {missing}")
            continue

        node_type = str(meta["node_type"])
        tier = str(meta["tier"])
        target_tier = str(meta.get("target_tier", ""))
        status = str(meta["status"])
        if node_type not in ALLOWED_NODE_TYPES:
            errors.append(f"{md_path}: invalid node_type '{node_type}'")
        if tier not in ALLOWED_TIERS:
            errors.append(f"{md_path}: invalid tier '{tier}'")
        if target_tier and target_tier not in ALLOWED_TARGET_TIERS:
            errors.append(f"{md_path}: invalid target_tier '{target_tier}'")
        if status not in ALLOWED_STATUSES:
            errors.append(f"{md_path}: invalid status '{status}'")

        raw_edges = meta.get("edges", {})
        assert isinstance(raw_edges, dict)
        for edge_label in raw_edges:
            if edge_label not in ALLOWED_EDGES:
                errors.append(f"{md_path}: invalid edge label '{edge_label}'")

        raw_triggers = meta.get("trigger_codes", [])
        raw_aliases = meta.get("aliases", [])
        assert isinstance(raw_triggers, list)
        assert isinstance(raw_aliases, list)

        card = Card(
            card_id=str(meta["id"]),
            title=str(meta["title"]),
            node_type=node_type,
            tier=tier,
            target_tier=target_tier,
            lang=str(meta["lang"]),
            min_ver=str(meta["min_ver"]),
            max_ver=str(meta["max_ver"]),
            verified_compiler=str(meta["verified_compiler"]),
            verified_at=str(meta["verified_at"]),
            status=status,
            source_url=str(meta["source_url"]),
            source_license=str(meta["source_license"]),
            path=md_path,
            body=body,
            trigger_codes=[str(x) for x in raw_triggers],
            aliases=[str(x) for x in raw_aliases],
            edges={k: [str(t) for t in v] for k, v in raw_edges.items()},
        )
        if card.est_tokens > PER_CARD_TOKEN_CAP:
            errors.append(
                f"{md_path}: body is ~{card.est_tokens} est. tokens "
                f"(exceeds cap of {PER_CARD_TOKEN_CAP})"
            )
        cards.append(card)

    by_id: dict[str, Card] = {}
    for card in cards:
        if card.card_id in by_id:
            errors.append(f"Duplicate card id '{card.card_id}'")
        by_id[card.card_id] = card

    for card in cards:
        for edge_type, targets in card.edges.items():
            for target in targets:
                if target not in by_id:
                    errors.append(
                        f"{card.card_id}: dangling {edge_type} link -> [[{target}]]"
                    )
        for target in WIKILINK_RE.findall(card.body):
            if target not in by_id:
                errors.append(
                    f"{card.card_id}: dangling body wikilink -> [[{target}]]"
                )

    if errors:
        raise RuntimeError("CKL validation failed:\n  - " + "\n  - ".join(errors))
    return cards


def format_tier_label(card: Card) -> str:
    if card.tier == "tier1_mechanical":
        return "Tier 1"
    if card.tier == "tier2_ckd_verified":
        return "Tier 2 (CKD)"
    if card.target_tier == "tier1_mechanical":
        return "Spec Example (-> Tier 1)"
    if card.target_tier == "tier2_ckd_verified":
        return "Spec Example (-> Tier 2)"
    return "Spec Example"


def write_index_md(cards: list[Card], index_path: Path) -> None:
    by_lang: dict[str, list[Card]] = {}
    for card in cards:
        by_lang.setdefault(card.lang, []).append(card)

    lines = [
        "# CKL Lexicon Index (`index.md`)",
        "",
        "> Auto-generated 1-line map for **Stage 1 Progressive Disclosure** "
        "(Karpathy LLM Wiki style).",
        "> Sample cards below are `spec_example` reference entries "
        "(toolchain-verified; not yet passed through a live local-model CKD loop).",
        "",
    ]
    for lang in sorted(by_lang):
        lines.append(f"## {lang}")
        lines.append("")
        lines.append("| Card | Type | Provenance | Versions | Triggers | Est. Tok |")
        lines.append("| :--- | :--- | :--- | :--- | :--- | :---: |")
        for card in sorted(by_lang[lang], key=lambda c: c.card_id):
            triggers = ", ".join(f"`{t}`" for t in card.trigger_codes) or "-"
            tier_label = format_tier_label(card)
            ver_range = f"`{card.min_ver}..{card.max_ver}`"
            row = (
                f"| [[{card.card_id}]] — {card.title} | `{card.node_type}` "
                f"| {tier_label} | {ver_range} | {triggers} | ~{card.est_tokens} |"
            )
            lines.append(row)
        lines.append("")

    index_path.write_text("\n".join(lines), encoding="utf-8")


def compile_sqlite(cards: list[Card], db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)
    try:
        conn.executescript(
            """
            CREATE TABLE cards (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                node_type TEXT NOT NULL,
                tier TEXT NOT NULL,
                target_tier TEXT NOT NULL,
                lang TEXT NOT NULL,
                min_ver TEXT NOT NULL,
                max_ver TEXT NOT NULL,
                verified_compiler TEXT NOT NULL,
                verified_at TEXT NOT NULL,
                status TEXT NOT NULL,
                source_url TEXT NOT NULL,
                source_license TEXT NOT NULL,
                est_tokens INTEGER NOT NULL,
                body TEXT NOT NULL
            );

            CREATE TABLE triggers (
                card_id TEXT NOT NULL,
                code TEXT NOT NULL
            );
            CREATE INDEX idx_triggers_code ON triggers(code);

            CREATE TABLE edges (
                src_id TEXT NOT NULL,
                edge_type TEXT NOT NULL,
                dst_id TEXT NOT NULL
            );
            CREATE INDEX idx_edges_src ON edges(src_id);

            CREATE VIRTUAL TABLE cards_fts USING fts5(
                id UNINDEXED,
                title,
                aliases,
                triggers,
                body
            );
            """
        )

        for c in cards:
            conn.execute(
                """
                INSERT INTO cards
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    c.card_id,
                    c.title,
                    c.node_type,
                    c.tier,
                    c.target_tier,
                    c.lang,
                    c.min_ver,
                    c.max_ver,
                    c.verified_compiler,
                    c.verified_at,
                    c.status,
                    c.source_url,
                    c.source_license,
                    c.est_tokens,
                    c.body,
                ),
            )
            for code in c.trigger_codes:
                conn.execute("INSERT INTO triggers VALUES (?, ?)", (c.card_id, code))
            for edge_type, targets in c.edges.items():
                for dst in targets:
                    conn.execute(
                        "INSERT INTO edges VALUES (?, ?, ?)",
                        (c.card_id, edge_type, dst),
                    )
            conn.execute(
                "INSERT INTO cards_fts VALUES (?, ?, ?, ?, ?)",
                (
                    c.card_id,
                    c.title,
                    " ".join(c.aliases),
                    " ".join(c.trigger_codes),
                    c.body,
                ),
            )
        conn.commit()
    finally:
        conn.close()


def cmd_build(args: argparse.Namespace) -> int:
    examples_dir = Path(args.examples).resolve()
    db_path = Path(args.out).resolve()
    cards = load_cards(examples_dir)
    index_path = examples_dir / "index.md"
    write_index_md(cards, index_path)
    compile_sqlite(cards, db_path)
    total_edges = sum(len(t) for c in cards for t in c.edges.values())
    print(
        f"[OK] Validated {len(cards)} CKL cards "
        f"({total_edges} verified edges, 0 dangling)."
    )
    print(f"[OK] Wrote Stage-1 index: {index_path}")
    print(f"[OK] Compiled SQLite FTS5 graph pack: {db_path}")
    return 0


def cmd_query(args: argparse.Namespace) -> int:
    db_path = Path(args.db).resolve()
    if not db_path.exists():
        print(f"[ERROR] Pack not found: {db_path}. Run 'build' first.", file=sys.stderr)
        return 1

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        seed_ids: list[str] = []
        if args.trigger:
            rows = conn.execute(
                "SELECT DISTINCT card_id FROM triggers WHERE LOWER(code) = LOWER(?)",
                (args.trigger,),
            ).fetchall()
            seed_ids = [r["card_id"] for r in rows]
        elif args.text:
            tokens = [t for t in re.findall(r"[A-Za-z0-9_]+", args.text) if t]
            if not tokens:
                print("[ERROR] Empty search query.", file=sys.stderr)
                return 1
            fts_query = " OR ".join(tokens)
            sql = (
                "SELECT id FROM cards_fts "
                "WHERE cards_fts MATCH ? ORDER BY rank LIMIT 5"
            )
            rows = conn.execute(sql, (fts_query,)).fetchall()
            seed_ids = [r["id"] for r in rows]
        else:
            msg = "[ERROR] Provide either --trigger CODE or --text QUERY."
            print(msg, file=sys.stderr)
            return 1

        ordered_ids: list[str] = []
        seen: set[str] = set()
        for sid in seed_ids:
            if sid not in seen:
                seen.add(sid)
                ordered_ids.append(sid)
            neighbors = conn.execute(
                """
                SELECT dst_id FROM edges
                WHERE src_id = ?
                  AND edge_type IN ('FIX_WITH', 'REPLACED_BY', 'REQUIRES')
                """,
                (sid,),
            ).fetchall()
            for nb in neighbors:
                nid = nb["dst_id"]
                if nid not in seen:
                    seen.add(nid)
                    ordered_ids.append(nid)

        selected: list[sqlite3.Row] = []
        token_sum = 0
        for cid in ordered_ids:
            row = conn.execute(
                "SELECT * FROM cards WHERE id = ? AND status = 'active'", (cid,)
            ).fetchone()
            if row is None:
                continue
            if args.lang and row["lang"].lower() != args.lang.lower():
                continue
            if args.ver and not version_in_range(
                args.ver, row["min_ver"], row["max_ver"]
            ):
                continue
            if len(selected) >= 5 or token_sum + row["est_tokens"] > LOOKUP_TOKEN_CAP:
                break
            selected.append(row)
            token_sum += row["est_tokens"]

        if not selected:
            print("[MISS] No matching active cards within version scope.")
            return 0

        print(
            f"[HIT] {len(selected)} card(s), ~{token_sum} est. tokens "
            f"(budget cap: {LOOKUP_TOKEN_CAP}, depth: 1-hop)"
        )
        print("=" * 72)
        for row in selected:
            ver_span = f"{row['lang']} {row['min_ver']}..{row['max_ver']}"
            print(
                f"### {row['id']} [{row['node_type']} | {row['tier']} | "
                f"{ver_span} | ~{row['est_tokens']} tok]"
            )
            print(row["body"])
            print("-" * 72)
        return 0
    finally:
        conn.close()


def cmd_extract_ruff(args: argparse.Namespace) -> int:
    code = args.code.upper()
    proc = subprocess.run(
        ["ruff", "rule", code, "--output-format", "json"],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        err = proc.stderr.strip()
        print(f"[ERROR] ruff rule {code} failed: {err}", file=sys.stderr)
        return proc.returncode

    ver_proc = subprocess.run(
        ["ruff", "--version"], capture_output=True, text=True, check=False
    )
    ruff_ver = ver_proc.stdout.strip() if ver_proc.returncode == 0 else "ruff"
    data = json.loads(proc.stdout)
    slug = f"python-3.13/rule-{code.lower()}-{data['name']}"
    node_type = "Delta" if code.startswith(("UP", "DTZ")) else "Gotcha"
    summary = str(data.get("summary", "")).replace('"', "'")
    today = datetime.now(tz=UTC).date().isoformat()
    v = sys.version_info
    py_ver = f"{v.major}.{v.minor}.{v.micro}"

    card_md = f"""---
id: {slug}
title: "{summary} ({code})"
node_type: {node_type}
tier: tier1_mechanical
lang: python
min_ver: "3.11"
max_ver: "3.13"
verified_compiler: "Python {py_ver}; {ruff_ver}"
verified_at: "{today}"
status: active
trigger_codes:
  - {code}
aliases:
  - {data["name"]}
source_url: "https://docs.astral.sh/ruff/rules/{data["name"]}/"
source_license: "MIT (ruff)"
edges: {{}}
---

## Mechanical Rule Summary (`{code}` / `{data["linter"]}`)
{summary}

Fix availability in ruff: `{data.get("fix", "Unknown")}`
"""
    print(card_md)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="CKL Graph Lexicon Demo CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_build = sub.add_parser(
        "build", help="Validate cards, write index.md, build SQLite pack"
    )
    p_build.add_argument(
        "--examples", default="examples", help="Path to examples directory"
    )
    p_build.add_argument(
        "--out", default="build/ckl_pack.sqlite", help="Output SQLite path"
    )
    p_build.set_defaults(func=cmd_build)

    p_query = sub.add_parser(
        "query", help="Run 1-hop version-scoped query against SQLite pack"
    )
    p_query.add_argument(
        "--db", default="build/ckl_pack.sqlite", help="Compiled SQLite path"
    )
    p_query.add_argument("--trigger", help="Linter/compiler code (e.g., DTZ003, E0382)")
    p_query.add_argument("--text", help="Free-text FTS5 query")
    p_query.add_argument("--lang", help="Language filter (e.g., python, rust)")
    p_query.add_argument("--ver", help="Target version/edition (e.g., 3.13, 2024)")
    p_query.set_defaults(func=cmd_query)

    p_ruff = sub.add_parser(
        "extract-ruff", help="Extract a Tier 1 card skeleton from local ruff"
    )
    p_ruff.add_argument("code", help="Ruff rule code (e.g., UP017, DTZ003, B006)")
    p_ruff.set_defaults(func=cmd_extract_ruff)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
