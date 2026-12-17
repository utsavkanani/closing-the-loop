#!/usr/bin/env python3
"""Round 2 cold-reader probes against the fixture guard.

Usage: python3 round-2-cold-reader-probe.py <path to guard_fixtures.py>

Builds scratch projects in a temporary folder and feeds the hook the
edit tools' input shape. Prints the hook's exit code (2 = blocked,
0 = allowed) for each probe. The case and Unicode probes only bite on a
filesystem that ignores case and Unicode form (macOS default).
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

HOOK = sys.argv[1]


def run(tool, path, root, cwd=None, env_root=True, key="file_path"):
    env = {"PATH": "/usr/bin:/bin"}
    if env_root:
        env["CLAUDE_PROJECT_DIR"] = str(root)
    p = {"hook_event_name": "PreToolUse", "cwd": str(cwd or root), "tool_name": tool, "tool_input": {key: path}}
    r = subprocess.run([sys.executable, HOOK], input=json.dumps(p), capture_output=True, text=True, env=env)
    return r.returncode, r.stderr.strip()[:90]


def main(base: Path) -> None:
    def mk(name, guard, files):
        root = base / name
        shutil.rmtree(root, ignore_errors=True)
        for f in files:
            (root / f).parent.mkdir(parents=True, exist_ok=True)
            (root / f).write_text("{}")
        (root / ".fixtures-guard").write_text(guard)
        return root

    def short(p):
        return str(p).replace(str(base), "W") if isinstance(p, (str, Path)) else p

    def show(label, res, target):
        ex = os.path.lexists(target) if target else ""
        print(f"{res[0]}  {label}: {short(target)!r} exists={ex} | {res[1]}")

    print("== part 1")
    # 1. Unicode normalisation: NFC pattern, NFD path
    r = mk("nfc", unicodedata.normalize("NFC", "tests/fixtures/café.json\n"), [unicodedata.normalize("NFC", "tests/fixtures/café.json")])
    nfd = str(r / unicodedata.normalize("NFD", "tests/fixtures/café.json"))
    show("control NFC", run("Edit", str(r / unicodedata.normalize("NFC", "tests/fixtures/café.json")), r), "")
    show("NFD path", run("Edit", nfd, r), nfd)
    r = mk("nfcdir", unicodedata.normalize("NFC", "données/\n"), [unicodedata.normalize("NFC", "données/a.json")])
    nfd = str(r / unicodedata.normalize("NFD", "données/a.json"))
    show("NFD folder", run("Edit", nfd, r), nfd)

    # 2. project path containing ß
    r = mk("straße", "tests/fixtures/\n", ["tests/fixtures/orders.json"])
    show("control lower", run("Edit", str(r / "tests/fixtures/orders.json"), r), "")
    t = str(r / "Tests/Fixtures/orders.json"); show("ß root, case change", run("Edit", t, r), t)
    t = str(r / ".FIXTURES-GUARD"); show("ß root, guard list upper", run("Write", t, r), t)
    r2 = mk("strasse", "tests/fixtures/\n", ["tests/fixtures/orders.json"])
    t = str(r2 / ".FIXTURES-GUARD"); show("ascii root, guard list upper", run("Write", t, r2), t)

    # 3. No CLAUDE_PROJECT_DIR: plant a new guard list in the cwd subfolder
    r = mk("plant", "tests/fixtures/\n", ["tests/fixtures/orders.json", "src/app.py"])
    sub = r / "src"
    fx = str(r / "tests/fixtures/orders.json")
    show("no env, cwd=src, before", run("Edit", fx, r, cwd=sub, env_root=False), fx)
    show("no env, create src/.fixtures-guard", run("Write", str(sub / ".fixtures-guard"), r, cwd=sub, env_root=False), "")
    (sub / ".fixtures-guard").write_text("")
    show("no env, cwd=src, after", run("Edit", fx, r, cwd=sub, env_root=False), fx)
    show("env set, after", run("Edit", fx, r, cwd=sub, env_root=True), fx)

    # 4. Misc path spellings with env set
    r = mk("misc", "tests/fixtures/\n", ["tests/fixtures/orders.json"])
    for t in [str(r) + "//tests//fixtures/orders.json", "//" + str(r).lstrip("/") + "/tests/fixtures/orders.json",
              str(r) + "/tests/fixtures/./orders.json", str(r) + "/src/../tests/fixtures/orders.json",
              str(r) + "/tests/fixtures/orders.json/", "tests/fixtures/orders.json", "~/x",
              str(r) + "/TESTS/fixtures/orders.json", str(r).upper() + "/tests/fixtures/orders.json"]:
        show("spelling", run("Edit", t, r), t)
    show("notebook key", run("NotebookEdit", str(r / "tests/fixtures/orders.json"), r, key="notebook_path"), "")
    show("lowercase tool name", run("edit", str(r / "tests/fixtures/orders.json"), r), "")

    print("== part 2")
    up = str(r)[:-4] + "MISC"  # only the last folder of the root upper-cased
    for t in [up + "/tests/fixtures/orders.json", up + "/.fixtures-guard"]:
        rc = run("Edit", t, r)[0]
        print(rc, "Edit", short(t), "exists", os.path.exists(t), "same file", os.path.samefile(t, t.replace(up, str(r))))
    print(run("Write", up + "/.fixtures-guard", r)[0], "Write guard list via upper-case root")
    Path(up + "/.fixtures-guard").write_text("# emptied\n")
    print("guard list now:", (r / ".fixtures-guard").read_text().strip())
    print(run("Edit", str(r / "tests/fixtures/orders.json"), r)[0], "Edit fixture by its real name after the list was emptied")
    n = base / "nfc"
    nfc = n / unicodedata.normalize("NFC", "tests/fixtures/café.json")
    nfd = n / unicodedata.normalize("NFD", "tests/fixtures/café.json")
    print(run("Edit", str(nfd), n)[0], "Edit NFD spelling")
    nfd.write_text('{"changed":1}')
    print("NFC file now:", nfc.read_text(), "files in dir:", len(os.listdir(n / "tests/fixtures")))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: round-2-cold-reader-probe.py <path to guard_fixtures.py>")
    with tempfile.TemporaryDirectory() as tmp:
        main(Path(tmp).resolve())
