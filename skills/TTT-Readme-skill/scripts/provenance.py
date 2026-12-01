#!/usr/bin/env python3
"""Provenance tracking and Zero-Mockup gate for README visual assets."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ASSET_REF_RE = re.compile(r"\./(assets/readme/[^\s\"'?,)>]+)")


def sha256_8(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:8]


def _git_head_short(repo_root: Path) -> str | None:
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo_root), "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        )
        val = proc.stdout.strip()
        return val or None
    except Exception:
        return None


def _rel_posix(repo_root: Path, p: Path) -> str:
    resolved = p if p.is_absolute() else (repo_root / p)
    resolved = resolved.resolve()
    try:
        return resolved.relative_to(repo_root.resolve()).as_posix()
    except ValueError:
        return resolved.as_posix()


def record(
    repo_root: Path,
    assets: list[Path],
    cmd: str,
    inputs: list[Path] | tuple[Path, ...] = (),
    note: str = "",
    legacy: bool = False,
) -> Path:
    """Update <repo_root>/assets/readme/provenance.json with metadata for generated assets."""
    repo = repo_root.resolve()
    prov_path = repo / "assets" / "readme" / "provenance.json"
    prov_path.parent.mkdir(parents=True, exist_ok=True)

    if prov_path.exists():
        try:
            data = json.loads(prov_path.read_text(encoding="utf-8"))
        except Exception:
            data = {"version": 1, "assets": {}}
    else:
        data = {"version": 1, "assets": {}}

    data.setdefault("version", 1)
    entries = data.setdefault("assets", {})

    commit = _git_head_short(repo)
    captured_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    input_records = []
    for inp in inputs:
        inp_p = inp if inp.is_absolute() else (repo / inp)
        if inp_p.exists():
            input_records.append({"path": _rel_posix(repo, inp_p), "sha256_8": sha256_8(inp_p)})

    for asset in assets:
        ap = asset if asset.is_absolute() else (repo / asset)
        if not ap.exists():
            raise FileNotFoundError(f"Cannot record missing asset: {ap}")
        key = _rel_posix(repo, ap)
        entries[key] = {
            "captured_at": captured_at,
            "cmd": cmd,
            "commit": commit,
            "inputs": input_records,
            "legacy": bool(legacy),
            "note": note,
            "sha256_8": sha256_8(ap),
        }

    prov_path.write_text(json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    return prov_path


def check(repo_root: Path, md_texts: list[str]) -> list[tuple[str, str]]:
    """Verify every README ./assets/readme/* image reference has valid provenance."""
    repo = repo_root.resolve()
    prov_path = repo / "assets" / "readme" / "provenance.json"

    refs: set[str] = set()
    for text in md_texts:
        for m in ASSET_REF_RE.finditer(text):
            refs.add(m.group(1))

    if not refs:
        return []
    if not prov_path.exists():
        return [("WARN", "no provenance.json; Zero-Mockup gate inactive.")]

    try:
        data = json.loads(prov_path.read_text(encoding="utf-8"))
        entries = data.get("assets", {})
    except Exception as exc:
        return [("ERROR", f"[provenance] Invalid provenance.json: {exc}")]

    issues: list[tuple[str, str]] = []
    head = _git_head_short(repo)
    legacy_count = 0

    for ref in sorted(refs):
        if ref not in entries:
            issues.append(("ERROR", f"[provenance] Referenced asset {ref} has no entry in provenance.json."))
            continue
        entry = entries[ref]
        asset_path = repo / ref
        if asset_path.exists() and entry.get("sha256_8") != sha256_8(asset_path):
            issues.append(("WARN", f"[provenance] {ref} was edited after capture (sha256 mismatch)."))
        if entry.get("legacy"):
            legacy_count += 1
        rec_commit = entry.get("commit")
        rec_inputs = [i.get("path") for i in entry.get("inputs", []) if isinstance(i, dict) and i.get("path")]
        if rec_commit and head and rec_commit != head and rec_inputs:
            try:
                proc = subprocess.run(
                    ["git", "-C", str(repo), "diff", "--name-only", rec_commit, "HEAD", "--", *rec_inputs],
                    capture_output=True,
                    text=True,
                    timeout=5,
                )
                if proc.returncode == 0 and proc.stdout.strip():
                    issues.append(("WARN", f"[provenance] {ref} evidence stale (inputs changed since {rec_commit})."))
            except Exception:
                pass

    if legacy_count:
        issues.append(("WARN", f"[provenance] {legacy_count} legacy asset(s) predate automated capture."))
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description="Record or check README asset provenance.")
    sub = parser.add_subparsers(dest="subcmd", required=True)

    rec = sub.add_parser("record", help="Record provenance for one or more assets.")
    rec.add_argument("--repo", type=Path, required=True, help="Target repository root.")
    rec.add_argument("--cmd", default="", help="Command that produced the asset(s).")
    rec.add_argument("--input", dest="inputs", action="append", default=[], type=Path, help="Source input path.")
    rec.add_argument("--note", default="", help="Optional note.")
    rec.add_argument("--legacy", action="store_true", help="Mark assets as pre-provenance legacy.")
    rec.add_argument("assets", nargs="+", type=Path, help="Asset file(s) to record.")

    chk = sub.add_parser("check", help="Check README assets against provenance.json.")
    chk.add_argument("repo", type=Path, help="Target repository root.")

    args = parser.parse_args()
    if args.subcmd == "record":
        out = record(
            args.repo,
            args.assets,
            cmd=args.cmd or " ".join(sys.argv),
            inputs=args.inputs,
            note=args.note,
            legacy=args.legacy,
        )
        print(f"Updated {out}")
        return 0

    repo = args.repo.resolve()
    texts = [p.read_text(encoding="utf-8") for p in [repo / "README.md", repo / "README.en.md"] if p.exists()]
    issues = check(repo, texts)
    for lvl, msg in issues:
        print(f"{lvl}: {msg}")
    return 1 if any(lvl == "ERROR" for lvl, _ in issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())
