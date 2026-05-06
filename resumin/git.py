import subprocess
from dataclasses import dataclass, field


@dataclass
class Commit:
    hash: str
    message: str
    files: list[str] = field(default_factory=list)


def get_commits(date: str) -> list[Commit]:
    """Return commits for a given date (YYYY-MM-DD) in the current git repo."""
    log = subprocess.run(
        ["git", "log", f"--since={date} 00:00", f"--until={date} 23:59:59",
         "--format=%H|%s", "--no-merges"],
        capture_output=True, text=True, check=True,
    )
    commits = []
    for line in log.stdout.strip().splitlines():
        if not line:
            continue
        hash_, message = line.split("|", 1)
        files_out = subprocess.run(
            ["git", "diff-tree", "--no-commit-id", "-r", "--name-only", hash_],
            capture_output=True, text=True, check=True,
        )
        files = files_out.stdout.strip().splitlines()
        commits.append(Commit(hash=hash_, message=message, files=files))
    return commits
