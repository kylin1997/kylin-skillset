#!/usr/bin/env python3
"""Bounded, read-only discovery and evidence checks for software modeling."""
import argparse
import json
from pathlib import PurePosixPath
import subprocess
import sys

IGNORED = {".git", "node_modules", "vendor", "dist", "build", "coverage", "__pycache__"}
LOCKS = {"package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lock", "poetry.lock", "Cargo.lock"}


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True).stdout


def resolve(repo, rev):
    return git(repo, "rev-parse", "--verify", "--end-of-options", rev + "^{commit}").decode().strip()


def clean_path(raw):
    p = PurePosixPath(raw)
    if not raw or p.is_absolute() or ".." in p.parts or "\\" in raw or "\0" in raw:
        raise ValueError(f"Invalid repository-relative path: {raw!r}")
    return str(p)


def decode(raw):
    return raw.decode("utf-8", "surrogateescape")


def rank(path):
    p = PurePosixPath(path)
    n = p.name.lower()
    if n.startswith("readme") or n in {"package.json", "pyproject.toml", "go.mod", "cargo.toml", "pom.xml"}:
        return 0
    directories = set(p.parts[:-1])
    if directories & {"example", "examples", "demo", "demos", "sample", "samples"}:
        return 5
    if directories & {"test", "tests", "__tests__"} or ".test." in n or ".spec." in n:
        return 4
    if p.stem.lower() in {"main", "index", "app", "__main__", "cli", "server"}:
        return 1
    if directories & {"src", "lib"}:
        return 2
    return 3


def inventory(repo, sha, scope, limit):
    args = [] if scope == "." else [scope]
    files = []
    for row in git(repo, "--literal-pathspecs", "ls-tree", "-r", "-z", sha, "--", *args).split(b"\0"):
        if not row:
            continue
        meta, path = row.split(b"\t", 1)
        if not meta.startswith((b"100644 blob ", b"100755 blob ")):
            continue
        path = decode(path)
        p = PurePosixPath(path)
        if set(p.parts) & IGNORED or p.name in LOCKS:
            continue
        files.append(path)
    files.sort(key=lambda p: (rank(p), len(PurePosixPath(p).parts), p))
    return {"commit": sha, "scope": scope, "count": len(files), "omitted": max(0, len(files)-limit), "paths": files[:limit]}


def changes(repo, base, sha, scope, limit):
    args = [] if scope == "." else [scope]
    raw = git(repo, "--literal-pathspecs", "diff", "--no-ext-diff", "--name-only", "--no-renames", "-z", base, sha, "--", *args)
    files = list(map(decode, filter(None, raw.split(b"\0"))))
    return {"base": base, "commit": sha, "scope": scope, "count": len(files),
            "omitted": max(0, len(files)-limit), "paths": files[:limit]}


def check(repo, sha, paths):
    outcomes = []
    for raw in paths:
        path = clean_path(raw)
        rows = git(repo, "--literal-pathspecs", "ls-tree", "-z", sha, "--", path).split(b"\0")
        valid = any(row.startswith((b"100644 blob ", b"100755 blob ")) and
                    row.partition(b"\t")[2] == path.encode("utf-8", "surrogateescape") for row in rows)
        outcomes.append({"path": path, "exists": valid})
    return {"commit": sha, "checks": outcomes}, all(item["exists"] for item in outcomes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".", help="Path to target Git checkout")
    parser.add_argument("--ref", default="HEAD", help="Committed snapshot, not working tree")
    subs = parser.add_subparsers(dest="command", required=True)
    for name in ("index", "changes"):
        cmd = subs.add_parser(name)
        cmd.add_argument("--scope", default=".", help="Repository-relative path")
        cmd.add_argument("--limit", type=int, default=24)
        if name == "changes":
            cmd.add_argument("--base", required=True, help="Prior committed snapshot")
    cmd = subs.add_parser("check-paths")
    cmd.add_argument("paths", nargs="+")
    ns = parser.parse_args()
    try:
        sha = resolve(ns.repo, ns.ref)
        if ns.command == "check-paths":
            if len(ns.paths) > 100:
                raise ValueError("Check at most 100 paths per call")
            result, ok = check(ns.repo, sha, ns.paths)
        else:
            if not 1 <= ns.limit <= 100:
                raise ValueError("--limit must be between 1 and 100")
            scope = clean_path(ns.scope)
            if ns.command == "index":
                result = inventory(ns.repo, sha, scope, ns.limit)
            else:
                result = changes(ns.repo, resolve(ns.repo, ns.base), sha, scope, ns.limit)
            ok = True
        print(json.dumps(result, separators=(",", ":")))
        return 0 if ok else 1
    except (ValueError, OSError, subprocess.CalledProcessError) as err:
        msg = err.stderr.decode(errors="replace").strip() if isinstance(err, subprocess.CalledProcessError) else str(err)
        print(json.dumps({"error": msg}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
