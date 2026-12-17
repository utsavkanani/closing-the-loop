import json, os, subprocess, sys, tempfile
from pathlib import Path
HOOK = str(Path(sys.argv[1]).resolve())
_tmp = tempfile.TemporaryDirectory()
work = Path(_tmp.name).resolve()
base = work / "proj"
outside = work / "shared_fixtures"
(base / "tests/fixtures").mkdir(parents=True)
(base / "tests/fixtures/orders.json").write_text("{}")
(base / ".fixtures-guard").write_text("tests/fixtures/*\n")
def run(path, tool="Edit", env_root=True, stdin=None, root=base):
    env = {"PATH": "/usr/bin:/bin"}
    if env_root: env["CLAUDE_PROJECT_DIR"] = str(root)
    p = stdin if stdin is not None else json.dumps({"cwd": str(root), "tool_name": tool, "tool_input": {"file_path": path}})
    r = subprocess.run([sys.executable, HOOK], input=p.encode() if isinstance(p,str) else p, capture_output=True, env=env)
    return r.returncode, r.stderr.decode(errors="replace").strip().splitlines()[-1:]
print("baseline", run("tests/fixtures/orders.json"))
print("case: Tests/Fixtures/orders.json", run("Tests/Fixtures/orders.json"))
print("case: abs upper", run(str(base) + "/TESTS/fixtures/orders.json"))
print("edit guard file itself", run(".fixtures-guard"))
print("NUL byte in path", run("tests/fixtures/orders.json\u0000x"))
print("very long path", run("a/"*3000 + "x"))
# symlink loop
os.symlink("loop2", base/"loop1"); os.symlink("loop1", base/"loop2")
print("symlink loop", run("loop1/x"))
# BOM
(base / ".fixtures-guard").write_bytes(b"\xef\xbb\xbftests/fixtures/*\n")
print("UTF-8 BOM guard", run("tests/fixtures/orders.json"))
(base / ".fixtures-guard").write_text("tests/fixtures/*\n", encoding="utf-16")
print("UTF-16 guard", run("tests/fixtures/orders.json"))
for pat in ["tests/fixtures/", "tests/fixtures", "./tests/fixtures/*", "/tests/fixtures/*", "tests/fixtures/**"]:
    (base / ".fixtures-guard").write_text(pat + "\n")
    print(f"pattern {pat!r}", run("tests/fixtures/orders.json"))
(base / ".fixtures-guard").write_text("tests/fixtures/*\n")
# fixtures dir symlinked outside project
outside.mkdir(); (outside/"a.json").write_text("{}")
os.symlink(outside, base/"tests/fixtures/shared")
print("fixture via symlinked dir to outside", run("tests/fixtures/shared/a.json"))
# broken symlink fixture
os.symlink(str(outside/"missing.json"), base/"tests/fixtures/dangling.json")
print("dangling symlink fixture", run("tests/fixtures/dangling.json", tool="Write"))
# guard file is a directory / unreadable
(base / ".fixtures-guard").unlink(); (base/".fixtures-guard").mkdir()
print("guard is a directory", run("tests/fixtures/orders.json"))
(base/".fixtures-guard").rmdir(); (base / ".fixtures-guard").write_text("tests/fixtures/*\n"); os.chmod(base/".fixtures-guard", 0)
print("guard unreadable", run("tests/fixtures/orders.json"))
os.chmod(base/".fixtures-guard", 0o644)
# no env, cwd in subdir
p = json.dumps({"cwd": str(base/"tests"), "tool_name":"Edit","tool_input":{"file_path": str(base/"tests/fixtures/orders.json")}})
print("no CLAUDE_PROJECT_DIR, cwd=subdir", run(None, env_root=False, stdin=p))
p = json.dumps({"tool_name":"Edit","tool_input":{"file_path": "tests/fixtures/orders.json"}})
print("no env, no cwd", run(None, env_root=False, stdin=p))
print("invalid utf-8 stdin", run(None, stdin=b'{"tool_name":"Edit","tool_input":{"file_path":"\xff"}}'))
os.unlink(base/"loop1"); os.unlink(base/"loop2")
_tmp.cleanup()
