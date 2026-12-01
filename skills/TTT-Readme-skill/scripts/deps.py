#!/usr/bin/env python3
"""Static module dependency extractor and draft cartograph TOML spec generator."""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import shutil
import subprocess
from collections import Counter, defaultdict, deque
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "dist", "build", "target", "__pycache__", ".next", ".nuxt"}

JS_IMPORT_RE = re.compile(r"""import\s+(?:[^'"]+\s+from\s+)?['"]([^'"]+)['"]""")
JS_REQUIRE_RE = re.compile(r"""require\(\s*['"]([^'"]+)['"]\s*\)""")
JS_DYN_IMPORT_RE = re.compile(r"""import\(\s*['"]([^'"]+)['"]\s*\)""")


def _iter_source_files(repo: Path) -> list[Path]:
    out: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(repo):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith("."))
        for fn in sorted(filenames):
            out.append(Path(dirpath) / fn)
    return out


def _collapse_id(rel_path: Path, depth: int) -> str:
    parts = rel_path.parts
    if len(parts) <= 1:
        return parts[0]
    if len(parts) <= depth:
        return "/".join(parts)
    return "/".join(parts[:depth])


def _count_nonblank_lines(p: Path) -> int:
    try:
        return sum(1 for ln in p.read_text(encoding="utf-8", errors="ignore").splitlines() if ln.strip())
    except Exception:
        return 0


def _resolve_python_module(repo: Path, mod_parts: list[str], extra_base: Path | None = None) -> Path | None:
    if not mod_parts:
        return None
    bases = [repo, repo / "src"]
    if extra_base is not None and extra_base not in bases:
        bases.append(extra_base)
    for base in bases:
        cand_py = base.joinpath(*mod_parts).with_suffix(".py")
        if cand_py.is_file():
            return cand_py
        cand_init = base.joinpath(*mod_parts, "__init__.py")
        if cand_init.is_file():
            return cand_init
    return None


def _extract_python_edges(repo: Path, files: list[Path]) -> list[tuple[Path, Path]]:
    edges: list[tuple[Path, Path]] = []
    py_files = [f for f in files if f.suffix == ".py"]
    for f in py_files:
        try:
            tree = ast.parse(f.read_text(encoding="utf-8", errors="ignore"), filename=str(f))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    tgt = _resolve_python_module(repo, alias.name.split("."), extra_base=f.parent)
                    if tgt and tgt != f:
                        edges.append((f, tgt))
            elif isinstance(node, ast.ImportFrom):
                if node.level > 0:
                    cur = f.parent
                    for _ in range(node.level - 1):
                        cur = cur.parent
                    try:
                        cur.relative_to(repo)
                    except ValueError:
                        continue
                    mod_parts = node.module.split(".") if node.module else []
                    base_parts = list(cur.relative_to(repo).parts) + mod_parts
                    tgt = _resolve_python_module(repo, base_parts)
                    if tgt and tgt != f:
                        edges.append((f, tgt))
                    elif not node.module:
                        for alias in node.names:
                            cand = _resolve_python_module(repo, base_parts + [alias.name])
                            if cand and cand != f:
                                edges.append((f, cand))
                elif node.module:
                    parts = node.module.split(".")
                    tgt = _resolve_python_module(repo, parts, extra_base=f.parent)
                    if not tgt:
                        for alias in node.names:
                            cand = _resolve_python_module(repo, parts + [alias.name], extra_base=f.parent)
                            if cand and cand != f:
                                edges.append((f, cand))
                    elif tgt != f:
                        edges.append((f, tgt))
    return edges


def _resolve_js_spec(src_file: Path, spec: str, repo: Path) -> Path | None:
    if not spec.startswith("."):
        return None
    raw = (src_file.parent / spec).resolve()
    try:
        raw.relative_to(repo)
    except ValueError:
        return None
    exts = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs")
    if raw.is_file():
        return raw
    for ext in exts:
        cand = Path(str(raw) + ext)
        if cand.is_file():
            return cand
    if raw.is_dir():
        for ext in exts:
            cand = raw / f"index{ext}"
            if cand.is_file():
                return cand
    return None


def _extract_js_edges(repo: Path, files: list[Path]) -> list[tuple[Path, Path]]:
    edges: list[tuple[Path, Path]] = []
    js_exts = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"}
    for f in files:
        if f.suffix.lower() not in js_exts:
            continue
        text = f.read_text(encoding="utf-8", errors="ignore")
        specs = set()
        for pat in (JS_IMPORT_RE, JS_REQUIRE_RE, JS_DYN_IMPORT_RE):
            specs.update(pat.findall(text))
        for spec in specs:
            tgt = _resolve_js_spec(f, spec, repo)
            if tgt and tgt != f:
                edges.append((f, tgt))
    return edges


def _extract_go_edges(repo: Path, depth: int) -> tuple[dict[str, dict], Counter[tuple[str, str]]]:
    nodes: dict[str, dict] = {}
    edge_counts: Counter[tuple[str, str]] = Counter()
    go_bin = shutil.which("go")
    go_mod = repo / "go.mod"
    if not go_bin or not go_mod.is_file():
        return (nodes, edge_counts)

    mod_prefix = ""
    for ln in go_mod.read_text(encoding="utf-8", errors="ignore").splitlines():
        m = re.match(r"^\s*module\s+(\S+)", ln)
        if m:
            mod_prefix = m.group(1)
            break

    try:
        proc = subprocess.run(
            [go_bin, "list", "-json", "./..."],
            cwd=repo,
            capture_output=True,
            text=True,
            timeout=60,
        )
    except Exception:
        return (nodes, edge_counts)
    if proc.returncode != 0 or not proc.stdout.strip():
        return (nodes, edge_counts)

    decoder = json.JSONDecoder()
    s = proc.stdout
    idx = 0
    pkgs: list[dict] = []
    while idx < len(s):
        while idx < len(s) and s[idx].isspace():
            idx += 1
        if idx >= len(s):
            break
        try:
            obj, end = decoder.raw_decode(s, idx)
            pkgs.append(obj)
            idx = end
        except json.JSONDecodeError:
            break

    import_to_node: dict[str, str] = {}
    for pkg in pkgs:
        pdir = Path(pkg.get("Dir", ""))
        try:
            rel_dir = pdir.relative_to(repo)
        except ValueError:
            continue
        nid = "root" if not rel_dir.parts else "/".join(rel_dir.parts[:depth])
        import_path = pkg.get("ImportPath", "")
        if import_path:
            import_to_node[import_path] = nid
        go_files = [pdir / gf for gf in pkg.get("GoFiles", []) if (pdir / gf).is_file()]
        info = nodes.setdefault(nid, {"files": set(), "loc": 0})
        for gf in go_files:
            rel_f = gf.relative_to(repo).as_posix()
            if rel_f not in info["files"]:
                info["files"].add(rel_f)
                info["loc"] += _count_nonblank_lines(gf)

    for pkg in pkgs:
        src_imp = pkg.get("ImportPath", "")
        src_nid = import_to_node.get(src_imp)
        if not src_nid:
            continue
        for imp in pkg.get("Imports", []):
            if mod_prefix and not imp.startswith(mod_prefix):
                continue
            dst_nid = import_to_node.get(imp)
            if dst_nid and dst_nid != src_nid:
                edge_counts[(src_nid, dst_nid)] += 1

    return (nodes, edge_counts)


def _extract_rust_edges(repo: Path) -> tuple[dict[str, dict], Counter[tuple[str, str]]]:
    nodes: dict[str, dict] = {}
    edge_counts: Counter[tuple[str, str]] = Counter()
    cargo = shutil.which("cargo")
    if not cargo or not (repo / "Cargo.toml").is_file():
        return (nodes, edge_counts)
    try:
        proc = subprocess.run(
            [cargo, "metadata", "--format-version", "1", "--no-deps", "--offline"],
            cwd=repo,
            capture_output=True,
            text=True,
            timeout=60,
        )
    except Exception:
        return (nodes, edge_counts)
    if proc.returncode != 0 or not proc.stdout.strip():
        return (nodes, edge_counts)
    try:
        meta = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return (nodes, edge_counts)

    ws_ids = set(meta.get("workspace_members", []))
    pkg_names: set[str] = set()
    for pkg in meta.get("packages", []):
        if ws_ids and pkg.get("id") not in ws_ids:
            continue
        name = pkg.get("name", "")
        if not name:
            continue
        pkg_names.add(name)
        mpath = Path(pkg.get("manifest_path", ""))
        pdir = mpath.parent if mpath else repo
        rs_files = [p for p in pdir.rglob("*.rs") if "target" not in p.parts]
        loc = sum(_count_nonblank_lines(p) for p in rs_files)
        rel_files = {p.relative_to(repo).as_posix() for p in rs_files if repo in p.parents}
        nodes[name] = {"files": rel_files, "loc": loc}

    for pkg in meta.get("packages", []):
        name = pkg.get("name", "")
        if name not in pkg_names:
            continue
        for dep in pkg.get("dependencies", []):
            dname = dep.get("name", "")
            if dname in pkg_names and dname != name:
                edge_counts[(name, dname)] += 1

    return (nodes, edge_counts)


def _tarjan_scc(node_ids: list[str], adj: dict[str, list[str]]) -> list[list[str]]:
    index = 0
    indices: dict[str, int] = {}
    lowlink: dict[str, int] = {}
    stack: list[str] = []
    on_stack: set[str] = set()
    cycles: list[list[str]] = []

    def strongconnect(v: str) -> None:
        nonlocal index
        indices[v] = index
        lowlink[v] = index
        index += 1
        stack.append(v)
        on_stack.add(v)
        for w in adj.get(v, []):
            if w not in indices:
                strongconnect(w)
                lowlink[v] = min(lowlink[v], lowlink[w])
            elif w in on_stack:
                lowlink[v] = min(lowlink[v], indices[w])
        if lowlink[v] == indices[v]:
            comp: list[str] = []
            while True:
                w = stack.pop()
                on_stack.remove(w)
                comp.append(w)
                if w == v:
                    break
            if len(comp) > 1:
                cycles.append(sorted(comp))

    for nid in node_ids:
        if nid not in indices:
            strongconnect(nid)
    return cycles


def analyze_repo(repo: Path, depth: int = 2, entries: list[str] = ()) -> dict:
    repo = repo.resolve()
    files = _iter_source_files(repo)

    nodes_map: dict[str, dict] = {}
    edge_counts: Counter[tuple[str, str]] = Counter()

    def _add_file(f: Path) -> str:
        rel = f.relative_to(repo)
        nid = _collapse_id(rel, depth)
        info = nodes_map.setdefault(nid, {"files": set(), "loc": 0})
        rel_s = rel.as_posix()
        if rel_s not in info["files"]:
            info["files"].add(rel_s)
            info["loc"] += _count_nonblank_lines(f)
        return nid

    code_exts = {".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"}
    for f in files:
        if f.suffix.lower() in code_exts:
            _add_file(f)

    for src, dst in _extract_python_edges(repo, files) + _extract_js_edges(repo, files):
        sn = _add_file(src)
        dn = _add_file(dst)
        if sn != dn:
            edge_counts[(sn, dn)] += 1

    go_nodes, go_edges = _extract_go_edges(repo, depth)
    for k, v in go_nodes.items():
        info = nodes_map.setdefault(k, {"files": set(), "loc": 0})
        info["files"].update(v["files"])
        info["loc"] += v["loc"]
    edge_counts.update(go_edges)

    rs_nodes, rs_edges = _extract_rust_edges(repo)
    for k, v in rs_nodes.items():
        info = nodes_map.setdefault(k, {"files": set(), "loc": 0})
        info["files"].update(v["files"])
        info["loc"] += v["loc"]
    edge_counts.update(rs_edges)

    node_ids = sorted(nodes_map.keys())
    adj: dict[str, list[str]] = defaultdict(list)
    fan_in: Counter[str] = Counter()
    for (u, v), cnt in sorted(edge_counts.items()):
        adj[u].append(v)
        fan_in[v] += cnt

    entry_nodes: list[str] = []
    for e in entries:
        ep = Path(e)
        if ep.is_absolute():
            try:
                ep = ep.relative_to(repo)
            except ValueError:
                pass
        cand = _collapse_id(ep, depth)
        if cand in nodes_map:
            entry_nodes.append(cand)
        elif e in nodes_map:
            entry_nodes.append(e)

    # BFS from entry nodes
    distances: dict[str, int] = {}
    q: deque[str] = deque()
    for en in entry_nodes:
        if en not in distances:
            distances[en] = 0
            q.append(en)
    while q:
        u = q.popleft()
        for v in adj.get(u, []):
            if v not in distances:
                distances[v] = distances[u] + 1
                q.append(v)

    cycles = _tarjan_scc(node_ids, adj)
    fan_in_top = [{"id": k, "fan_in": v} for k, v in fan_in.most_common(5)]

    return {
        "nodes": [
            {"id": nid, "files": len(nodes_map[nid]["files"]), "loc": nodes_map[nid]["loc"]}
            for nid in node_ids
        ],
        "edges": [
            {"from": u, "to": v, "count": cnt}
            for (u, v), cnt in sorted(edge_counts.items())
        ],
        "cycles": cycles,
        "fan_in_top": fan_in_top,
        "entry_reach": sorted(distances.keys()),
        "_distances": distances,
    }


def _toml_str(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


def _safe_id(raw: str, used: set[str]) -> str:
    base = re.sub(r"[^A-Za-z0-9_\-]", "_", raw).strip("_") or "node"
    cand = base
    i = 2
    while cand in used:
        cand = f"{base}_{i}"
        i += 1
    used.add(cand)
    return cand


def write_toml_spec(data: dict, out_path: Path, repo: Path) -> None:
    nodes = data["nodes"]
    edges = data["edges"]
    distances: dict[str, int] = data.get("_distances", {})

    # Determine layer per node (up to 4 layers)
    if distances:
        max_d = max(distances.values())
        if max_d >= 3 or len(distances) < len(nodes):
            layer_ids = [("l0", "ENTRY"), ("l1", "CORE"), ("l2", "SUPPORT"), ("other", "OTHER")]
        else:
            names = ["ENTRY", "CORE", "SUPPORT", "OTHER"]
            layer_ids = [(f"l{i}", names[i]) for i in range(max_d + 1)]
    else:
        layer_ids = [("core", "MODULES")]

    used_layers: set[str] = set()
    node_layer: dict[str, str] = {}
    for n in nodes:
        nid = n["id"]
        if not distances:
            lid = "core"
        elif nid not in distances:
            lid = "other"
        else:
            d = distances[nid]
            lid = f"l{min(d, len(layer_ids) - 1)}"
            if lid == "l3" and any(x[0] == "other" for x in layer_ids):
                lid = "other"
        node_layer[nid] = lid
        used_layers.add(lid)

    layer_defs = [(lid, lbl) for lid, lbl in layer_ids if lid in used_layers]

    counts = sorted(e["count"] for e in edges)
    if counts:
        t1 = counts[len(counts) // 3]
        t2 = counts[(2 * len(counts)) // 3]
    else:
        t1 = t2 = 1

    used_ids: set[str] = set()
    id_map: dict[str, str] = {}
    for n in nodes:
        id_map[n["id"]] = _safe_id(n["id"], used_ids)

    lines = [
        "# draft from deps.py; prune to <= 12 nodes and rename labels before rendering",
        f"title = {_toml_str(repo.name + ' architecture')}",
        'desc = "Static module import topology"',
        'layout = "strata"',
        "width = 720",
        'source = "import scan @{sha}"',
        'accent_dark = "#e0a96d"',
        'accent_light = "#9a6700"',
        "",
    ]
    for lid, lbl in layer_defs:
        lines.append(f'[[layers]]\nid = "{lid}"\nlabel = "{lbl}"\n')

    for n in nodes:
        raw_id = n["id"]
        sid = id_map[raw_id]
        label = Path(raw_id).stem if raw_id.endswith(".py") else raw_id
        lines.append(
            f'[[nodes]]\nid = {_toml_str(sid)}\nlabel = {_toml_str(label)}\n'
            f'layer = "{node_layer[raw_id]}"\nvolume = {max(1, n["loc"])}\n'
        )

    for e in edges:
        c = e["count"]
        w = 1 if c <= t1 else (2 if c <= t2 else 3)
        lines.append(
            f'[[edges]]\nfrom = {_toml_str(id_map[e["from"]])}\nto = {_toml_str(id_map[e["to"]])}\n'
            f'kind = "sync"\nweight = {w}\n'
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze static module dependencies and emit JSON or a cartograph TOML draft.")
    parser.add_argument("repo", type=Path, nargs="?", default=Path("."), help="Repository path.")
    parser.add_argument("--depth", type=int, default=2, help="Path segment collapse depth (default 2).")
    parser.add_argument("--entry", action="append", default=[], help="Entrypoint file or module id for BFS reachability.")
    parser.add_argument("--json", dest="json_out", type=Path, default=None, help="Write JSON output to file.")
    parser.add_argument("--spec", dest="spec_out", type=Path, default=None, help="Write draft cartograph TOML spec.")
    args = parser.parse_args()

    repo = args.repo.resolve()
    data = analyze_repo(repo, depth=args.depth, entries=args.entry)
    public = {k: v for k, v in data.items() if not k.startswith("_")}
    payload = json.dumps(public, indent=2, ensure_ascii=False)

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(payload + "\n", encoding="utf-8")
    elif not args.spec_out:
        print(payload)

    if args.spec_out:
        write_toml_spec(data, args.spec_out, repo)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
