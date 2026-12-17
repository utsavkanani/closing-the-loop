"""Probe the fixture guard with edge cases.

Run: python3 -I round-1-code-critic-probe.py path/to/guard_fixtures.py
"""
import json, os, subprocess, sys, tempfile
from pathlib import Path

HOOK = Path(sys.argv[1]).resolve()


def hook(root, payload, env_root=True):
    env = {"PATH": "/usr/bin:/bin"}
    if env_root:
        env["CLAUDE_PROJECT_DIR"] = str(root)
    text = payload if isinstance(payload, str) else json.dumps(payload)
    r = subprocess.run([sys.executable, str(HOOK)], input=text, capture_output=True, text=True, env=env)
    return r.returncode, r.stderr.strip().splitlines()[-1:] if r.stderr else []


def edit(path, tool="Edit", cwd=None):
    p = {"tool_name": tool, "tool_input": {"file_path": path}}
    if cwd:
        p["cwd"] = cwd
    return p


def show(label, result):
    print(f"exit {result[0]}  {label}  {result[1]}")


def main(base):
    def fresh(guard=b"tests/fixtures/*\n"):
        root = Path(tempfile.mkdtemp(dir=base)).resolve()
        (root / "tests/fixtures").mkdir(parents=True)
        (root / "src").mkdir()
        (root / "tests/fixtures/orders.json").write_text("{}")
        (root / ".fixtures-guard").write_bytes(guard)
        return root

    r = fresh()
    F = str(r / "tests/fixtures/orders.json")
    show("baseline absolute", hook(r, edit(F)))
    show("Edit the guard file itself", hook(r, edit(str(r / ".fixtures-guard"))))
    show("Write the guard file itself", hook(r, edit(str(r / ".fixtures-guard"), "Write")))
    cased = str(r / "Tests/Fixtures/orders.json")
    print("   case-changed path exists on disk:", os.path.exists(cased))
    show("case-changed path", hook(r, edit(cased)))
    (r / "alias").symlink_to("tests/fixtures")
    show("through symlinked dir", hook(r, edit(str(r / "alias/orders.json"))))
    outside = Path(tempfile.mkdtemp(dir=base)).resolve()
    (outside / "real.json").write_text("{}")
    (r / "tests/fixtures/linked.json").symlink_to(outside / "real.json")
    show("fixture that is a symlink to a file outside root", hook(r, edit(str(r / "tests/fixtures/linked.json"))))
    show("relative path, cwd=src (tool would resolve vs cwd)", hook(r, edit("../tests/fixtures/orders.json", cwd=str(r / "src"))))
    show("NUL byte in path", hook(r, edit(F + "\x00")))
    show("file_path is a list", hook(r, {"tool_name": "Edit", "tool_input": {"file_path": [F]}}))
    show("no CLAUDE_PROJECT_DIR, cwd = subdir src", hook(r, edit(F, cwd=str(r / "src")), env_root=False))

    for label, guard in [
        ("pattern 'tests/fixtures/'", b"tests/fixtures/\n"),
        ("pattern 'tests/fixtures'", b"tests/fixtures\n"),
        ("pattern './tests/fixtures/*'", b"./tests/fixtures/*\n"),
        ("pattern '/tests/fixtures/*'", b"/tests/fixtures/*\n"),
        ("pattern 'tests\\fixtures\\*' (Windows style)", b"tests\\fixtures\\*\n"),
        ("pattern with trailing comment", b"tests/fixtures/*  # evidence\n"),
        ("guard file with UTF-8 BOM", b"\xef\xbb\xbftests/fixtures/*\n"),
        ("guard file with CRLF", b"tests/fixtures/*\r\n"),
        ("guard file not UTF-8 (latin-1 byte)", b"# caf\xe9\ntests/fixtures/*\n"),
    ]:
        rr = fresh(guard)
        show(label, hook(rr, edit(str(rr / "tests/fixtures/orders.json"))))

    rr = fresh()
    (rr / ".fixtures-guard").unlink()
    (rr / ".fixtures-guard").mkdir()
    show("guard path is a directory", hook(rr, edit(str(rr / "tests/fixtures/orders.json"))))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        main(Path(tmp))
