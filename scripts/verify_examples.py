#!/usr/bin/env python3
"""Deterministic toolchain verifier for CKL sample cards.

Executes every tagged code block in `examples/`:
  - <!-- ckl:verify --> (python)           `python -W error` + `ruff check`
  - <!-- ckl:expect-ruff=CODE --> (python) confirms `ruff check --select CODE`
  - <!-- ckl:verify --> (rust)             `rustc --edition 2024 -D warnings` + run
  - <!-- ckl:expect-rustc=CODE --> (rust)  confirms `rustc` fails with error[CODE]

Exit code 0 ONLY if every single card snippet passes.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

BLOCK_RE = re.compile(
    r"<!--\s*ckl:(?P<directive>[A-Za-z0-9_=-]+)\s*-->\s*\n"
    r"```(?P<lang>python|rust)\n(?P<code>.*?)```",
    re.DOTALL,
)


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def tool_version(cmd: list[str]) -> str:
    proc = run_cmd(cmd)
    out = (proc.stdout or proc.stderr).strip().splitlines()
    return out[0] if proc.returncode == 0 and out else "NOT FOUND"


def verify_python_ok(code: str, tmpdir: Path) -> tuple[bool, str]:
    src = tmpdir / "snippet.py"
    src.write_text(code, encoding="utf-8")

    py_res = run_cmd([sys.executable, "-W", "error", str(src)])
    if py_res.returncode != 0:
        return False, f"python -W error failed: {py_res.stderr.strip()}"

    ruff_cmd = [
        "ruff",
        "check",
        "--no-cache",
        "--select",
        "E,F,B,UP,DTZ",
        "--target-version",
        "py313",
        str(src),
    ]
    ruff_res = run_cmd(ruff_cmd)
    if ruff_res.returncode != 0:
        return False, f"ruff check failed: {ruff_res.stdout.strip()}"

    return True, "python -W error PASS + ruff clean"


def verify_python_expect_ruff(
    code: str, expected_code: str, tmpdir: Path
) -> tuple[bool, str]:
    src = tmpdir / "anti_pattern.py"
    src.write_text(code, encoding="utf-8")

    ruff_cmd = [
        "ruff",
        "check",
        "--no-cache",
        "--select",
        expected_code,
        "--target-version",
        "py313",
        str(src),
    ]
    ruff_res = run_cmd(ruff_cmd)
    if ruff_res.returncode == 0 or expected_code not in ruff_res.stdout:
        got = ruff_res.stdout.strip() or "clean"
        return False, f"expected ruff {expected_code}, got: {got}"

    return True, f"confirmed ruff triggers {expected_code}"


def verify_rust_ok(code: str, tmpdir: Path) -> tuple[bool, str]:
    src = tmpdir / "main.rs"
    exe = tmpdir / ("main_bin.exe" if sys.platform == "win32" else "main_bin")
    src.write_text(code, encoding="utf-8")

    comp_cmd = [
        "rustc",
        "--edition",
        "2024",
        "-D",
        "warnings",
        str(src),
        "-o",
        str(exe),
    ]
    comp = run_cmd(comp_cmd)
    if comp.returncode != 0:
        return False, f"rustc failed: {comp.stderr.strip()}"

    run = run_cmd([str(exe)])
    if run.returncode != 0:
        return False, f"binary exited {run.returncode}: {run.stderr.strip()}"

    return True, "rustc --edition 2024 -D warnings PASS + binary PASS"


def verify_rust_expect_err(
    code: str, expected_code: str, tmpdir: Path
) -> tuple[bool, str]:
    src = tmpdir / "anti_pattern.rs"
    exe = tmpdir / ("bad_bin.exe" if sys.platform == "win32" else "bad_bin")
    src.write_text(code, encoding="utf-8")

    comp = run_cmd(["rustc", "--edition", "2024", str(src), "-o", str(exe)])
    marker = f"error[{expected_code}]"
    if comp.returncode == 0 or marker not in comp.stderr:
        err = comp.stderr.strip()
        return False, f"expected {marker}, got exit={comp.returncode}: {err}"

    return True, f"confirmed rustc --edition 2024 triggers {marker}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify all CKL example snippets")
    parser.add_argument(
        "--examples", default="examples", help="Path to examples directory"
    )
    args = parser.parse_args()

    examples_dir = Path(args.examples).resolve()
    print("=== Local Toolchain ===")
    print(f"Python: {tool_version([sys.executable, '--version'])}")
    print(f"Ruff:   {tool_version(['ruff', '--version'])}")
    print(f"Rustc:  {tool_version(['rustc', '--version'])}")
    print("=======================\n")

    passed = 0
    failed = 0

    for md_path in sorted(examples_dir.rglob("*.md")):
        if md_path.name.lower() == "index.md":
            continue
        text = md_path.read_text(encoding="utf-8")
        matches = list(BLOCK_RE.finditer(text))
        rel = md_path.relative_to(examples_dir)
        if not matches:
            print(f"[WARN] No tagged verification blocks in {rel}")
            continue

        for idx, match in enumerate(matches, start=1):
            directive = match.group("directive")
            lang = match.group("lang")
            code = match.group("code")

            with tempfile.TemporaryDirectory() as tmp:
                tmpdir = Path(tmp)
                if directive == "verify" and lang == "python":
                    ok, detail = verify_python_ok(code, tmpdir)
                elif directive.startswith("expect-ruff=") and lang == "python":
                    ok, detail = verify_python_expect_ruff(
                        code, directive.split("=", 1)[1], tmpdir
                    )
                elif directive == "verify" and lang == "rust":
                    ok, detail = verify_rust_ok(code, tmpdir)
                elif directive.startswith("expect-rustc=") and lang == "rust":
                    ok, detail = verify_rust_expect_err(
                        code, directive.split("=", 1)[1], tmpdir
                    )
                else:
                    ok = False
                    detail = f"unsupported directive '{directive}' for '{lang}'"

            status = "PASS" if ok else "FAIL"
            print(f"[{status}] {rel} (#{idx} {directive}): {detail}")
            if ok:
                passed += 1
            else:
                failed += 1

    print(f"\nSummary: {passed} passed, {failed} failed.")
    return 0 if failed == 0 and passed > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
