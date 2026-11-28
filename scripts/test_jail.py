#!/usr/bin/env python3
"""Self-check of agents.jail: shell probes inside the real bwrap. Run: python3 test_jail.py (needs a live hc core)."""
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from agents import jail  # noqa: E402

base = Path(tempfile.mkdtemp(prefix="ar-jail-test-", dir="/var/tmp"))  # kept: nothing is deleted
repo, run, other = base / "repo", base / "run", base / "other"
for d in (repo, run, other):
    d.mkdir()
subprocess.run(["git", "init", "-q", str(repo)], check=True)
H = str(Path.home())

PROBES = {  # name: (agent, shell command, should succeed)
    "write cwd": ("claude", f"touch {repo}/f", True),
    "git commit in cwd": ("claude", f"cd {repo} && git add f && git -c user.name=t -c user.email=t@t commit -qm t", True),
    "write .git/hooks": ("claude", f"touch {repo}/.git/hooks/post-checkout", False),
    "write .git/config": ("claude", f"echo >> {repo}/.git/config", False),
    "write --rw path": ("claude", f"touch {run}/r", True),
    "write rest of /var/tmp": ("claude", f"touch {other}/x", False),
    "mktemp -d in TMPDIR": ("claude", 'd=$(mktemp -d) && touch "$d/x" && case "$d" in /var/tmp/ar-jail-test-*) ;; *) false;; esac', True),
    "home hidden": ("claude", f"test ! -e {H}/.ssh -a ! -e {H}/.config/gh -a ! -e {H}/Projects -a ! -e {H}/.netrc", True),
    "toolchain visible": ("claude", f"test -x {H}/.local/bin/hc -a -r {H}/.gitconfig", True),
    "claude config ro": ("claude", f"test ! -w {H}/.claude/settings.json -a ! -w {H}/.claude/hooks", True),
    "claude state rw": ("claude", f"test -w {H}/.claude/projects", True),
    "claude.json private copy": ("claude", f"test -s {H}/.claude.json && echo AR_JAIL_MARK >> {H}/.claude.json", True),
    "codex binary ro": ("codex", f"test -w {H}/.codex -a ! -w {H}/.codex/packages -a ! -w {H}/.codex/config.toml", True),
    "other agents' state hidden": ("codex", f"test ! -e {H}/.claude -a ! -e {H}/.gemini", True),
    "opencode service password hidden": ("opencode", f"test ! -s {H}/.config/opencode/service.json", True),
    "opencode asks denied, config ro": ("opencode", f"! grep -q '\"ask\"' {H}/.config/opencode/opencode.json && ! echo >> {H}/.config/opencode/opencode.json", True),
    "agy rewrites its bin": ("agy", f"test -w {H}/.gemini/antigravity-cli/bin -a ! -w {H}/.gemini/antigravity-cli/updater", True),
    "ssh agent hidden": ("claude", 'test -z "$SSH_AUTH_SOCK" -a ! -e /run/user/$(id -u)/gcr', True),
    "dbus hidden": ("claude", "test ! -e /run/user/$(id -u)/bus", True),
    "dbus for agy": ("agy", "test -S /run/user/$(id -u)/bus", True),
    "docker hidden": ("claude", "test ! -S /run/docker.sock", True),
    "hc reachable": ("claude", "hc ls --json >/dev/null", True),
    "claude trusts cwd": ("claude", f"jq -e '.projects[\"{repo}\"].hasTrustDialogAccepted' {H}/.claude.json", True),
    "codex trusts cwd, config ro": ("codex", f"grep -qF 'projects.\"{repo}\"' {H}/.codex/config.toml && ! echo >> {H}/.codex/config.toml", True),
    "agy trusts cwd, config ro": ("agy", f"jq -e '.trustedWorkspaces | index(\"{repo}\")' {H}/.gemini/antigravity-cli/settings.json >/dev/null && ! echo >> {H}/.gemini/antigravity-cli/settings.json", True),
    "node cache off disk": ("claude", 'echo "module.exports=1" > /tmp/m.js && node -e "require(\'module\').enableCompileCache(); require(\'/tmp/m.js\')" && test -z "$(ls -A "$TMPDIR")"', True),
}

failed = []
for name, (agent, probe, want) in PROBES.items():
    argv, fds = jail(agent, ["bash", "-c", probe], repo, rw=[run], tmp=base / "tmp" / name.replace(" ", "-"))
    got = subprocess.run(argv, pass_fds=fds, capture_output=True).returncode == 0
    print(("ok  " if got == want else "FAIL"), name)
    if got != want:
        failed.append(name)
assert b"AR_JAIL_MARK" not in Path(H, ".claude.json").read_bytes(), "real ~/.claude.json changed"
for real in (".claude.json", ".codex/config.toml", ".gemini/antigravity-cli/settings.json"):
    assert str(base).encode() not in Path(H, real).read_bytes(), f"trust leaked into real ~/{real}"
assert not failed, failed
print("jail self-check ok;", base)
