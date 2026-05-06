import subprocess
from dataclasses import dataclass, field


@dataclass
class Commit:
    hash: str
    message: str
    files: list[str] = field(default_factory=list)


_SEP = "---COMMIT---"


def get_commits(date: str) -> list[Commit]:
    """Return commits for a given date (YYYY-MM-DD) in a single git call."""
    out = subprocess.run(
        ["git", "log",
         f"--since={date} 00:00", f"--until={date} 23:59:59",
         "--no-merges", "--name-only",
         f"--format={_SEP}%H|%s"],
        capture_output=True, text=True, check=True,
    ).stdout

    commits = []
    for block in out.split(_SEP):
        block = block.strip()
        if not block:
            continue
        lines = block.splitlines()
        hash_, message = lines[0].split("|", 1)
        files = [l for l in lines[1:] if l.strip()]
        commits.append(Commit(hash=hash_, message=message, files=files))
    return commits
