#!/usr/bin/env python3
"""Fingerprint a repository: languages, manifests, entrypoints, commands, and archetype guess."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tomllib
from collections import Counter
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "dist", "build", "target", "__pycache__", ".next", ".nuxt"}

EXT_LANG = {
    ".py": "Python",
    ".js": "JavaScript",
    ".mjs": "JavaScript",
    ".cjs": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".jsx": "JavaScript",
    ".go": "Go",
    ".rs": "Rust",
    ".sh": "Shell",
    ".tex": "TeX",
    ".rb": "Ruby",
    ".java": "Java",
    ".kt": "Kotlin",
    ".swift": "Swift",
    ".c": "C",
    ".cpp": "C++",
    ".h": "C/C++",
    ".ipynb": "Jupyter",
}


def _iter_files(repo: Path, max_depth: int = 6):
    root_depth = len(repo.parts)
    for dirpath, dirnames, filenames in os.walk(repo):
        dp = Path(dirpath)
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith("."))
        if len(dp.parts) - root_depth >= max_depth:
            dirnames[:] = []
        for fn in sorted(filenames):
            yield dp / fn


def probe_repo(repo: Path) -> dict:
    repo = repo.resolve()
    lang_counts: Counter[str] = Counter()
    manifests: list[str] = []
    entrypoints: list[dict[str, str]] = []
    deps: set[str] = set()
    test_cmd: str | None = None
    dev_cmd: str | None = None
    ipynb_count = 0
    sub_manifests = 0
    is_monorepo_cfg = False
    mono_reasons: list[str] = []

    root_files = {p.name: p for p in repo.iterdir() if p.is_file()}

    for p in _iter_files(repo):
        rel = p.relative_to(repo).as_posix()
        ext = p.suffix.lower()
        if ext in EXT_LANG:
            lang_counts[EXT_LANG[ext]] += 1
        if ext == ".ipynb":
            ipynb_count += 1
        if p.name in ("package.json", "pyproject.toml", "Cargo.toml", "go.mod", "go.work", "pnpm-workspace.yaml", "Makefile"):
            manifests.append(rel)
            parts = Path(rel).parts
            if len(parts) >= 3 and parts[0] in ("packages", "apps", "crates"):
                sub_manifests += 1

    # package.json
    if "package.json" in root_files:
        try:
            pkg = json.loads(root_files["package.json"].read_text(encoding="utf-8"))
            if "workspaces" in pkg:
                is_monorepo_cfg = True
                mono_reasons.append("package.json declares workspaces")
            for k in ("dependencies", "devDependencies", "peerDependencies"):
                if isinstance(pkg.get(k), dict):
                    deps.update(pkg[k].keys())
            b = pkg.get("bin")
            if isinstance(b, str):
                entrypoints.append({"kind": "npm-bin", "cmd_or_path": b})
            elif isinstance(b, dict):
                for name, target in b.items():
                    entrypoints.append({"kind": "npm-bin", "cmd_or_path": f"{name} -> {target}"})
            if isinstance(pkg.get("main"), str):
                entrypoints.append({"kind": "npm-main", "cmd_or_path": pkg["main"]})
            scripts = pkg.get("scripts") or {}
            if isinstance(scripts, dict):
                if "start" in scripts:
                    entrypoints.append({"kind": "npm-start", "cmd_or_path": scripts["start"]})
                if "dev" in scripts:
                    dev_cmd = dev_cmd or "npm run dev"
                    entrypoints.append({"kind": "npm-dev", "cmd_or_path": scripts["dev"]})
                if "test" in scripts and "no test specified" not in str(scripts["test"]):
                    test_cmd = test_cmd or "npm test"
        except Exception:
            pass

    if "pnpm-workspace.yaml" in root_files:
        is_monorepo_cfg = True
        mono_reasons.append("pnpm-workspace.yaml present")

    # pyproject.toml
    if "pyproject.toml" in root_files:
        try:
            pp = tomllib.loads(root_files["pyproject.toml"].read_text(encoding="utf-8"))
            proj = pp.get("project", {})
            for d in proj.get("dependencies", []) or []:
                m = re.match(r"([A-Za-z0-9_.\-]+)", str(d))
                if m:
                    deps.add(m.group(1).lower())
            for name, target in (proj.get("scripts") or {}).items():
                entrypoints.append({"kind": "py-script", "cmd_or_path": f"{name} = {target}"})
            poetry_scripts = ((pp.get("tool") or {}).get("poetry") or {}).get("scripts") or {}
            for name, target in poetry_scripts.items():
                entrypoints.append({"kind": "poetry-script", "cmd_or_path": f"{name} = {target}"})
            if "pytest" in deps or (repo / "tests").is_dir():
                test_cmd = test_cmd or "pytest"
        except Exception:
            pass

    # Cargo.toml
    if "Cargo.toml" in root_files:
        try:
            cargo = tomllib.loads(root_files["Cargo.toml"].read_text(encoding="utf-8"))
            for k in ("dependencies", "dev-dependencies"):
                if isinstance(cargo.get(k), dict):
                    deps.update(cargo[k].keys())
            ws_members = (cargo.get("workspace") or {}).get("members") or []
            if len(ws_members) > 1:
                is_monorepo_cfg = True
                mono_reasons.append(f"Cargo workspace has {len(ws_members)} members")
            for b in cargo.get("bin") or []:
                if isinstance(b, dict):
                    entrypoints.append({"kind": "cargo-bin", "cmd_or_path": str(b.get("path") or b.get("name"))})
            if (repo / "src" / "main.rs").is_file():
                entrypoints.append({"kind": "cargo-main", "cmd_or_path": "src/main.rs"})
            test_cmd = test_cmd or "cargo test"
        except Exception:
            pass

    # go.mod / go.work / package main
    if "go.work" in root_files:
        is_monorepo_cfg = True
        mono_reasons.append("go.work present")
    if "go.mod" in root_files:
        test_cmd = test_cmd or "go test ./..."
        gm_text = root_files["go.mod"].read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(r"^\s*([a-zA-Z0-9.\-_/]+)\s+v[0-9]", gm_text, re.M):
            deps.add(m.group(1).lower())
        seen_go_dirs: set[str] = set()
        for gp in _iter_files(repo, max_depth=3):
            if gp.suffix == ".go":
                rel_dir = gp.parent.relative_to(repo).as_posix()
                if rel_dir in seen_go_dirs:
                    continue
                if rel_dir == "." or rel_dir.startswith("cmd/") or rel_dir == "cmd":
                    head = gp.read_text(encoding="utf-8", errors="ignore")[:500]
                    if re.search(r"^\s*package\s+main\b", head, re.M):
                        seen_go_dirs.add(rel_dir)
                        entrypoints.append({"kind": "go-main", "cmd_or_path": rel_dir})

    # Executable root *.sh
    for p in sorted(repo.iterdir()):
        if p.is_file() and p.suffix == ".sh" and os.access(p, os.X_OK):
            entrypoints.append({"kind": "shell", "cmd_or_path": p.name})

    # Makefile first 5 targets
    if "Makefile" in root_files:
        targets: list[str] = []
        for ln in root_files["Makefile"].read_text(encoding="utf-8", errors="ignore").splitlines():
            m = re.match(r"^([A-Za-z0-9_.\-]+)\s*:(?!=)", ln)
            if m and not m.group(1).startswith("."):
                targets.append(m.group(1))
                if len(targets) >= 5:
                    break
        for t in targets:
            entrypoints.append({"kind": "make", "cmd_or_path": f"make {t}"})
            if t == "test" and not test_cmd:
                test_cmd = "make test"
            if t == "dev" and not dev_cmd:
                dev_cmd = "make dev"

    # Archetype heuristics
    deps_lower = {d.lower() for d in deps}
    reasons: list[str] = []
    if is_monorepo_cfg or sub_manifests >= 2:
        archetype = "monorepo"
        reasons.extend(mono_reasons)
        if sub_manifests >= 2:
            reasons.append(f"{sub_manifests} manifests under packages/apps/crates")
    elif deps_lower & {"react", "vue", "svelte", "next", "nuxt", "vite", "electron", "@tauri-apps/api", "@tauri-apps/cli"} or any(
        d.startswith("@tauri-apps/") for d in deps_lower
    ):
        archetype = "webapp"
        hits = sorted(d for d in deps_lower if d in {"react", "vue", "svelte", "next", "nuxt", "vite", "electron"} or d.startswith("@tauri-apps"))
        reasons.append(f"web/desktop deps detected: {', '.join(hits[:5])}")
    elif deps_lower & {"torch", "jax", "tensorflow", "transformers", "lightning", "pytorch-lightning"} or ipynb_count >= 2:
        archetype = "ml"
        hits = sorted(deps_lower & {"torch", "jax", "tensorflow", "transformers", "lightning", "pytorch-lightning"})
        if hits:
            reasons.append(f"ML deps detected: {', '.join(hits)}")
        if ipynb_count >= 2:
            reasons.append(f"{ipynb_count} notebooks present")
    elif any(ep["kind"] in ("npm-bin", "py-script", "poetry-script", "cargo-bin", "go-main", "shell") for ep in entrypoints) or (
        deps_lower & {"click", "typer", "cobra", "clap", "commander", "yargs"}
    ):
        archetype = "cli"
        ep_kinds = sorted({ep["kind"] for ep in entrypoints if ep["kind"] in ("npm-bin", "py-script", "poetry-script", "cargo-bin", "go-main", "shell")})
        if ep_kinds:
            reasons.append(f"executable entrypoints: {', '.join(ep_kinds)}")
        cli_deps = sorted(deps_lower & {"click", "typer", "cobra", "clap", "commander", "yargs"})
        if cli_deps:
            reasons.append(f"CLI framework deps: {', '.join(cli_deps)}")
    else:
        archetype = "sdk"
        reasons.append("no workspace, web UI, ML, or CLI entrypoint signals; defaulting to SDK/library")

    return {
        "languages": [k for k, _ in lang_counts.most_common()],
        "manifests": sorted(manifests),
        "entrypoints": entrypoints,
        "test_cmd": test_cmd,
        "dev_cmd": dev_cmd,
        "archetype_guess": archetype,
        "archetype_reasons": reasons,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Probe repository structure, entrypoints, and archetype.")
    parser.add_argument("repo", type=Path, nargs="?", default=Path("."), help="Repository path.")
    parser.add_argument("--json", dest="json_out", type=Path, default=None, help="Write JSON output to file.")
    args = parser.parse_args()

    result = probe_repo(args.repo)
    payload = json.dumps(result, indent=2, ensure_ascii=False)
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
