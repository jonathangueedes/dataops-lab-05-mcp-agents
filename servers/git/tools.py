from __future__ import annotations

import subprocess
from pathlib import Path


def _git(repo: str, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(Path(repo)), *args],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()


def git_status(repo: str) -> str:
    return _git(repo, "status", "--short")


def git_recent_commits(repo: str, count: int = 5) -> list[str]:
    return _git(repo, "log", f"-{count}", "--oneline").splitlines()
