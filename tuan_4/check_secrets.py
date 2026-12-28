"""Check common plaintext secrets in text files and reachable Git history. No values printed."""
import re
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = {
    "AWS access ID": rb"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b",
    "AWS secret": rb"(?i)aws_(?:secret_access_key|session_token)\s*=\s*[\w+/=]{32,}",
    "presigned URL": rb"(?i)X-Amz-Signature=[0-9a-f]{64}",
    "private key": rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
    "Bearer": rb"(?i)Bearer [A-Za-z0-9._~-]{30,}",
    "GitHub token": rb"\b(?:gh[pousr]_|github_pat_)[A-Za-z0-9_]{32,}",
    "unsubscribe": rb"(?i)https://sns\.[a-z0-9-]+\.amazonaws\.com/.*unsubscribe",
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def project_files():
    if (ROOT/".git").exists() or os.environ.get("GIT_DIR"):
        return git("ls-files", "--cached", "--others", "--exclude-standard", "-z").decode().split("\0")
    return [p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts]


def scan(label, body):
    if b"\0" in body:
        return
    for reason, pattern in PATTERNS.items():
        if re.search(pattern, body):
            findings.add((label, reason))


if __name__ == "__main__":
    findings = set()
    names = project_files()
    for name in filter(None, names):
        path = ROOT / name
        if path.is_file() and not path.is_symlink():
            if path.name in (".demo-token", ".env", "credentials"):
                findings.add((name, "private file"))
            scan(name, path.read_bytes())
    if not (ROOT/".git").exists() and not os.environ.get("GIT_DIR"):
        print("Source archive only, Git history unavailable. Findings:", len(findings))
        raise SystemExit(bool(findings))
    history = git("log", "--all", "--full-history", "-m", "-p", "--no-ext-diff", "--format=commit %H")
    for commit in history.split(b"\ncommit "):
        scan(commit.splitlines()[0].decode()[:19], commit)
    print("Commits:", git("rev-list", "--all", "--count").decode().strip(), "findings:", len(findings))
    for item in sorted(findings):
        print(*item)
    raise SystemExit(bool(findings))
