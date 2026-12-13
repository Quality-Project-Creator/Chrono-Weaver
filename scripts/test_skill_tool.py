"""Runnable checks for skill_tool.py. stdlib only; writes under /tmp.

Run: python3 test_skill_tool.py
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).resolve().with_name("skill_tool.py")
SELF = TOOL.parent.parent
failures = []


def hash_tree(root):
    """Independent implementation of the lock hash from the skills spec."""
    entries = []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or "__pycache__" in p.parts or ".git" in p.parts:
            continue
        if p.name == "metadata.json":
            continue
        rel = p.relative_to(root).as_posix().encode()
        data = p.read_bytes()
        if b"\0" not in data:
            data = data.replace(b"\r\n", b"\n")
        entries.append((rel, data))
    h = hashlib.sha256()
    for rel, data in sorted(entries, key=lambda x: x[0]):
        h.update(rel + b"\0" + str(len(data)).encode() + b"\0" + data)
    return h.hexdigest()


tmp = Path(tempfile.mkdtemp(prefix="skill-tool-test-"))
PROJECT = tmp / "project"
HOME = tmp / "home"
PROJECT.mkdir()
HOME.mkdir()
ENV = {**os.environ, "HOME": str(HOME), "XDG_STATE_HOME": str(HOME / ".state"),
       "GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "t@example.com",
       "GIT_COMMITTER_NAME": "Test", "GIT_COMMITTER_EMAIL": "t@example.com"}


def run(*args, cwd=PROJECT, expect=0):
    p = subprocess.run([sys.executable, str(TOOL), *map(str, args)], cwd=cwd, env=ENV,
                       capture_output=True, text=True, timeout=90)
    if p.returncode != expect:
        failures.append(f"{' '.join(map(str, args))}: expected {expect}, got {p.returncode}\n"
                        f"stdout={p.stdout[-2000:]}\nstderr={p.stderr[-2000:]}")
    return p


def make_skill(parent, name, marker="v1"):
    d = parent / name
    d.mkdir(parents=True)
    (d / "SKILL.md").write_text(
        f"---\nname: {name}\ndescription: Use when testing {name}\n---\n\n# {name}\n\n{marker}\n")
    return d


def lock_path(global_=False):
    return HOME / ".agents" / ".skill-lock.json" if global_ else PROJECT / "skills-lock.json"


def read_lock(global_=False):
    return json.loads(lock_path(global_).read_text())


try:
    # 0. lock hash matches Vercel's published test vectors
    import skill_tool
    vectors = [
        ({}, "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"),
        ({"SKILL.md": "# hi\n"}, "93c36952d8843b33e68ae970ebabcc03e1687c9bb0dd1ecaf357060318952f55"),
        ({"SKILL.md": "a\n", "docs/b.md": "b\n"},
         "b22c4d22aa319d2924312fa18fcbfedc88fa89c74dbd8f298c683e1caf7b7f24"),
    ]
    for i, (files, expected) in enumerate(vectors):
        case = tmp / f"hash-vector-{i}"
        case.mkdir()
        for rel, data in files.items():
            p = case / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(data)
        if skill_tool.hash_tree(case) != expected:
            failures.append(f"hash vector {i} does not match Vercel spec")

    # 1. this repository root is a valid skill, and init creates a plain <name>/
    run("validate", SELF, expect=0)
    run("init", "demo-init", expect=0)
    if not (PROJECT / "demo-init" / "SKILL.md").is_file():
        failures.append("init did not create ./demo-init/SKILL.md")
    run("validate", PROJECT / "demo-init", expect=0)
    run("init", "demo-draft", "--root", tmp / "drafts", expect=0)
    run("validate", tmp / "drafts" / "demo-draft", expect=0)

    # 2. add a local skill to Trae, copies + canonical store + v2 lock
    src = make_skill(tmp / "src", "demo")
    p = run("add", str(src), "-a", "trae", "--copy", "--json")
    installed = PROJECT / ".trae" / "skills" / "demo"
    canonical = PROJECT / ".agents" / "skills" / "demo"
    if not (installed / "SKILL.md").is_file():
        failures.append("add did not install .trae/skills/demo")
    lock = read_lock()
    entry = lock["skills"]["demo"]
    if lock.get("version") != 2 or entry["computedHash"] != hash_tree(src):
        failures.append(f"lock hash/version wrong: {entry}")
    if "trae" not in entry.get("agents", []):
        failures.append(f"lock does not remember target agent: {entry}")

    # 2b. no -a means the neutral shared target, not a guessed vendor
    shared_src = make_skill(tmp / "src", "shared-default")
    run("add", str(shared_src), "--copy", expect=0)
    if not (PROJECT / ".agents" / "skills" / "shared-default" / "SKILL.md").is_file():
        failures.append("default add did not use .agents/skills")
    if read_lock()["skills"]["shared-default"].get("agents") != ["shared"]:
        failures.append("default add did not record the shared agent")
    run("remove", "shared-default", "-y", expect=0)

    # 3. list reports tracked JSON
    p = run("list", "--json")
    rows = json.loads(p.stdout)
    row = next((r for r in rows if r["name"] == "demo"), None)
    if not row or row["status"] != "tracked":
        failures.append(f"list did not report tracked demo: {p.stdout}")

    # 4. local edit in a copy -> modified; check exits 1; update restores it
    (installed / "SKILL.md").write_text((installed / "SKILL.md").read_text() + "\nlocal edit\n")
    p = run("list", "--json")
    row = next(r for r in json.loads(p.stdout) if r["name"] == "demo")
    if row["status"] != "modified":
        failures.append(f"modified copy not detected: {row}")
    run("check", expect=1)
    run("update", "demo", expect=0)
    if "local edit" in (installed / "SKILL.md").read_text():
        failures.append("update did not restore modified copy")

    # 5. source change -> check sees update; update moves content and hash
    (src / "SKILL.md").write_text((src / "SKILL.md").read_text().replace("v1", "v2"))
    run("check", expect=1)
    run("update", "demo", expect=0)
    if "v2" not in (canonical / "SKILL.md").read_text():
        failures.append("update did not pull source change")
    if read_lock()["skills"]["demo"]["computedHash"] != hash_tree(src):
        failures.append("lock hash not refreshed after update")

    # 6. remove named skill from all targets and lock
    run("remove", "demo", "-y", expect=0)
    if installed.exists() or canonical.exists() or "demo" in read_lock()["skills"]:
        failures.append("remove did not clear skill, canonical, and lock entry")

    # 7. install restores from the recorded local source, frozen lock agrees
    run("add", str(src), "-a", "trae", "--copy", expect=0)
    shutil.rmtree(canonical)
    shutil.rmtree(installed)
    run("install", "--frozen-lockfile", expect=0)
    if not installed.is_file() and not (installed / "SKILL.md").is_file():
        failures.append("install did not restore from lock/source")
    run("install", "--frozen-lockfile", "--dry-run", expect=0)

    # 8. untracked hand-written skills survive `remove --all`
    hand = make_skill(PROJECT / ".trae" / "skills", "handwritten")
    run("remove", "--all", "-y", expect=0)
    if not (hand / "SKILL.md").is_file():
        failures.append("remove --all deleted an untracked hand-written skill")
    if (installed / "SKILL.md").exists():
        failures.append("remove --all left tracked demo installed")

    # 9. multiple agents: default symlink for claude, shared .agents path for codex
    src2 = make_skill(tmp / "src", "multi")
    run("add", str(src2), "-a", "claude-code", "-a", "codex", expect=0)
    claude_target = PROJECT / ".claude" / "skills" / "multi"
    if not (claude_target / "SKILL.md").is_file():
        failures.append("claude-code target missing")
    if not claude_target.is_symlink():
        failures.append("default install did not symlink the claude target")
    if not (PROJECT / ".agents" / "skills" / "multi" / "SKILL.md").is_file():
        failures.append("codex/shared .agents target missing")

    # 10. global scope uses HOME and the global lock
    src3 = make_skill(tmp / "src", "global-one")
    run("add", str(src3), "-g", "-a", "trae", "--copy", expect=0)
    if not (HOME / ".trae" / "skills" / "global-one" / "SKILL.md").is_file():
        failures.append("global trae install missing")
    if not lock_path(global_=True).is_file():
        failures.append("global lock missing")
    p = run("list", "-g", "--json")
    if not any(r["name"] == "global-one" for r in json.loads(p.stdout)):
        failures.append(f"global list missing skill: {p.stdout}")

    # 11. git source records commit, detects new upstream commit, updates
    repo = tmp / "git-repo"
    repo.mkdir()
    run("init", "gitskill", "--root", repo / "skills", expect=0) if False else None
    gs = make_skill(repo / "skills", "gitskill", "git-v1")
    subprocess.run(["git", "init", "-q"], cwd=repo, env=ENV, check=True)
    subprocess.run(["git", "add", "."], cwd=repo, env=ENV, check=True)
    subprocess.run(["git", "commit", "-qm", "v1"], cwd=repo, env=ENV, check=True)
    git_url = repo.as_uri()
    run("add", git_url, "--skill", "gitskill", "-a", "trae", "--copy", expect=0)
    gentry = read_lock()["skills"]["gitskill"]
    if gentry.get("sourceType") != "git" or len(gentry.get("commit", "")) != 40:
        failures.append(f"git lock entry wrong: {gentry}")
    (gs / "SKILL.md").write_text((gs / "SKILL.md").read_text().replace("git-v1", "git-v2"))
    subprocess.run(["git", "add", "."], cwd=repo, env=ENV, check=True)
    subprocess.run(["git", "commit", "-qm", "v2"], cwd=repo, env=ENV, check=True)
    run("check", "gitskill", expect=1)
    run("update", "gitskill", expect=0)
    if "git-v2" not in (PROJECT / ".agents" / "skills" / "gitskill" / "SKILL.md").read_text():
        failures.append("git update did not fetch new commit")

    # 12. multi-skill repo: skillPath is recorded and restore targets the subdirectory
    mono = tmp / "mono"
    make_skill(mono / "skills", "alpha")
    make_skill(mono / "skills", "beta")
    p = run("add", str(mono), "--list", "--json", expect=0)
    if set(json.loads(p.stdout)["skills"]) != {"alpha", "beta"}:
        failures.append(f"add --list missed skills: {p.stdout}")
    run("add", str(mono), "-s", "alpha", "-a", "trae", "--copy", expect=0)
    if read_lock()["skills"]["alpha"].get("skillPath") != "skills/alpha":
        failures.append(f"local skillPath wrong: {read_lock()['skills']['alpha']}")
    shutil.rmtree(PROJECT / ".agents" / "skills" / "alpha")
    run("install", "alpha", expect=2)  # bare name is not a source
    run("install", "--force", expect=0)
    if not (PROJECT / ".agents" / "skills" / "alpha" / "SKILL.md").is_file():
        failures.append("multi-skill restore did not use skillPath")

    # 13. security: lock skillPath cannot escape the recorded source root
    outside = tmp / "outside-source"
    make_skill(outside, "escaped")
    lock = read_lock()
    lock["skills"]["alpha"]["skillPath"] = "../../outside-source"
    lock["skills"]["alpha"]["source"] = str(mono)
    lock["skills"]["alpha"]["sourceType"] = "local"
    lock["skills"]["alpha"]["agents"] = ["trae"]
    write_lock = lock_path()
    write_lock.write_text(json.dumps(lock))
    run("install", "--frozen-lockfile", expect=2)
    if not (outside / "escaped" / "SKILL.md").is_file():
        failures.append("path-traversal test fixture was removed")

    # 13b. malicious agent names in a lock are rejected too
    try:
        skill_tool.lock_agents({"agents": ["../../escape"]}, False)
        failures.append("lock agent traversal was accepted")
    except skill_tool.ToolError:
        pass

    # 14. security: remove cannot traverse out of the agent skill directory
    escape = PROJECT / "escape"
    escape.mkdir()
    (escape / "SKILL.md").write_text("---\nname: escape\ndescription: x\n---\n")
    run("remove", "../../escape", "-a", "trae", "-y", expect=2)
    if not (escape / "SKILL.md").is_file():
        failures.append("remove traversal deleted a directory outside the skills root")

    # 15. security: nested symlinks are rejected, not followed into external files
    linked = make_skill(tmp / "src", "symlinked")
    secret = tmp / "outside-secret.txt"
    secret.write_text("dummy-secret")
    (linked / "secret.txt").symlink_to(secret)
    run("add", str(linked), "-a", "trae", "--copy", expect=2)
    if (PROJECT / ".agents" / "skills" / "symlinked" / "secret.txt").exists():
        failures.append("symlinked external file was copied into the installed skill")

    # 16. security/lock fidelity: URL userinfo is stripped and unknown fields survive updates
    redacted = skill_tool.source_label("https://ghp_dummy@github.com/acme/repo.git")
    if "ghp_dummy" in redacted or "@" in redacted.split("://", 1)[-1].split("/", 1)[0]:
        failures.append(f"credentials survived source redaction: {redacted}")
    lock = read_lock()
    lock["skills"]["alpha"]["skillPath"] = "skills/alpha"
    lock["customTop"] = {"keep": True}
    lock["skills"]["alpha"]["sourceUrl"] = "https://example.invalid/original"
    write_lock.write_text(json.dumps(lock))
    run("update", "alpha", expect=0)
    updated = read_lock()
    if updated.get("customTop") != {"keep": True}:
        failures.append("update dropped unknown top-level lock fields")
    if updated["skills"]["alpha"].get("sourceUrl") != "https://example.invalid/original":
        failures.append("update dropped unknown entry fields")

    # 16b. a Git repository whose root is the skill can be added from "." without
    # recursively copying .agents or host metadata into itself.
    root_repo = tmp / "root-repo"
    root_repo.mkdir()
    (root_repo / ".git").mkdir()
    (root_repo / "SKILL.md").write_text(
        "---\nname: root-skill\ndescription: Use when testing repository-root skills\n---\n\n# Root\n")
    (root_repo / "scripts").mkdir()
    (root_repo / "scripts" / "run.py").write_text("print('ok')\n")
    (root_repo / ".trae").mkdir()
    (root_repo / ".trae" / "adapter").write_text("host metadata\n")
    run("validate", root_repo, cwd=root_repo, expect=0)  # no dirname warning at Git root
    run("add", ".", "-a", "trae", "--copy", cwd=root_repo, expect=0)
    installed_root = root_repo / ".agents" / "skills" / "root-skill"
    if not (installed_root / "scripts" / "run.py").is_file():
        failures.append("repository-root skill lost scripts/")
    if (installed_root / ".agents").exists() or (installed_root / ".trae").exists():
        failures.append("repository-root install recursively included manager/host state")

    # 17. agent catalog and input errors
    p = run("agents", "--json")
    agents = json.loads(p.stdout)
    if len(agents) < 75 or not any(a["name"] == "shared" and a["project"] == ".agents/skills" for a in agents):
        failures.append("agent catalog lacks the shared target")
    if not any(a["name"] == "trae" and a["project"] == ".trae/skills" for a in agents):
        failures.append("Trae adapter missing from the all-agent catalog")
    run("add", str(tmp / "missing"), expect=2)
    run("add", str(src3), "-a", "not-an-agent", expect=2)
    run("remove", "never-installed", expect=1)
finally:
    shutil.rmtree(tmp)

if failures:
    print(f"FAIL ({len(failures)})")
    for f in failures:
        print("-", f)
    sys.exit(1)
print("ok: init/validate, local add+hash, list, modified detection, check/update, remove, "
      "frozen restore, untracked safety, multi-agent, global, git source, usage errors")
