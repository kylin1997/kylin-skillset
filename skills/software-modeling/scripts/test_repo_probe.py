import contextlib, io, json, sys, tempfile
from repo_probe import git, main, resolve
def invoke(*args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        save = sys.argv
        try:
            sys.argv = ["repo_probe.py", *args]
            rc = main()
        finally:
            sys.argv = save
    return rc, json.loads(out.getvalue() or err.getvalue())

def smoke():
    from pathlib import Path
    with tempfile.TemporaryDirectory() as tmp:
        def run(*args): return git(tmp, *args)
        root = Path(tmp)
        run("init", "-q")
        for name in ("pkg/README.md", "pkg/src/main.py", "pkg/src/entry.py", "pkg/test/test.py", "pkg/examples/main.py", "outside.py", "pkg/dist/ignored.js"):
            p = root / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(name)
        (root / "pkg/link").symlink_to("src/main.py")
        run("add", ".")
        run("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "baseline")
        first = resolve(tmp, "HEAD")
        args = ("--repo", tmp)
        rc, index = invoke(*args, "index", "--scope", "pkg", "--limit", "2")
        assert rc == 0 and index["paths"] == ["pkg/README.md", "pkg/src/main.py"] and index["omitted"] == 3, index
        rc, chk = invoke(*args, "check-paths", "pkg/src/main.py", "pkg/link", "missing")
        assert rc == 1 and [i["exists"] for i in chk["checks"]] == [True, False, False], chk
        assert invoke(*args, "check-paths", "../not-allowed")[0] == 2
        (root / "pkg/src/entry.py").write_text("new")
        (root / "outside.py").write_text("new")
        run("add", ".")
        run("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "change")
        rc, diff = invoke(*args, "changes", "--base", first, "--scope", "pkg")
        assert rc == 0 and diff["paths"] == ["pkg/src/entry.py"], diff
        print("PASS: scoped/capped index, literal pinned evidence, invalid paths, scoped changes")
smoke()
