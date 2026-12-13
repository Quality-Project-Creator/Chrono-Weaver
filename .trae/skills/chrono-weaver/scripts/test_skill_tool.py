"""One runnable check for skill_tool.py. stdlib only; writes under /tmp."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).resolve().with_name("skill_tool.py")
SELF = TOOL.parent.parent
failures = []


def run(*args, expect):
    p = subprocess.run([sys.executable, str(TOOL), *map(str, args)],
                       capture_output=True, text=True)
    if p.returncode != expect:
        failures.append(f"{' '.join(map(str, args))}: expected {expect}, got {p.returncode}\n"
                        f"stdout={p.stdout}\nstderr={p.stderr}")
    return p


tmp = Path(tempfile.mkdtemp(prefix="skill-tool-test-"))
try:
    # 1. self-check is clean
    p = run("check", SELF, expect=0)
    if "WARN" in p.stdout:
        failures.append(f"self-check produced warnings: {p.stdout}")

    # 2. init both kinds, then check them
    for kind in ("technique", "discipline"):
        d = tmp / "skills"
        name = f"demo-{kind}"
        run("init", name, "--root", d, "--kind", kind, expect=0)
        sk = d / name / "SKILL.md"
        text = sk.read_text()
        assert f"name: {name}" in text
        assert "Use when" in text
        run("check", d / name, expect=0)
        run("init", name, "--root", d, expect=2)  # refuses to overwrite

    # 3. invalid names
    run("init", "Bad_Name", "--root", tmp / "x", expect=2)

    # 4. folded description rejected, bad name rejected, broken link caught
    bad = tmp / "bad"
    bad.mkdir()
    (bad / "SKILL.md").write_text(
        "---\nname: Bad\ndescription: >\n  folded text\n---\n\n# Bad\n\nSee [gone](missing.md).\n")
    p = run("check", bad, expect=1)
    for needle in ("block scalar", "must match", "broken relative link"):
        if needle not in p.stdout:
            failures.append(f"bad skill: missing {needle!r} in output:\n{p.stdout}")

    # 4b. broken link inside a reference file is caught too
    (bad / "reference.md").write_text("# Ref\n\nSee [gone](nope.md).\n")
    p = run("check", bad, expect=1)
    if "broken relative link in reference.md" not in p.stdout:
        failures.append(f"reference-file link not checked:\n{p.stdout}")

    # 5. install copies the whole tree including scripts/, is idempotent
    draft = tmp / "draft" / "my-tool"
    (draft / "scripts").mkdir(parents=True)
    (draft / "SKILL.md").write_text(
        "---\nname: my-tool\ndescription: Use when testing installs\n---\n\n# My Tool\n\n"
        "Run `scripts/run.py`.\n")
    (draft / "scripts" / "run.py").write_text("print('ok')\n")
    root = tmp / "installed"
    p = run("install", draft, "--root", root, expect=0)
    dest = root / "my-tool"
    if not (dest / "scripts" / "run.py").is_file():
        failures.append("install did not copy scripts/run.py")
    run("install", draft, "--root", root, expect=0)

    # 6. orphan in installed dir is reported but preserved
    (dest / "old-notes.md").write_text("keep me\n")
    p = run("install", draft, "--root", root, expect=0)
    if "old-notes.md" not in p.stdout or not (dest / "old-notes.md").is_file():
        failures.append(f"orphan not reported/preserved: {p.stdout}")

    # 7. invalid draft is not installed
    broken = tmp / "broken"
    broken.mkdir()
    (broken / "SKILL.md").write_text("---\nname: Broken\ndescription: x\n---\n")
    run("install", broken, "--root", tmp / "nope", expect=1)
    if (tmp / "nope" / "Broken").exists():
        failures.append("invalid draft was installed")

    # 8. usage errors
    run("check", tmp / "absent", expect=2)
    run("check", SELF, "--bogus", expect=2)
finally:
    shutil.rmtree(tmp)

if failures:
    print("FAIL")
    for f in failures:
        print("-", f)
    sys.exit(1)
print("ok 12 scenarios: self-check, init x2, overwrite guard, bad name, folded description, "
      "bad name field, broken link, recursive install, idempotency, orphan warning, "
      "invalid-install abort, usage errors")
