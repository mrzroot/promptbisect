"""Binary search and minimal constraint diff over prompt revisions."""

from __future__ import annotations

import difflib
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable


@dataclass(frozen=True)
class Revision:
    rev_id: str
    message: str
    content: str
    output: str | None = None


@dataclass
class BisectStep:
    index: int
    rev_id: str
    passed: bool
    failures: list[str] = field(default_factory=list)


@dataclass
class BisectResult:
    culprit: Revision | None
    last_good: Revision | None
    probes: int
    total_revisions: int
    steps: list[BisectStep]
    diff_lines: list[str]


def bisect_revisions(
    revisions: list[Revision],
    predicate: Callable[[Revision], tuple[bool, list[str]]],
    *,
    good_idx: int = 0,
    bad_idx: int | None = None,
) -> BisectResult:
    """Find the first bad revision between ``good_idx`` and ``bad_idx`` in O(log N) probes."""
    if len(revisions) < 2:
        raise ValueError(f"need at least 2 revisions to bisect, found {len(revisions)}")
    hi = len(revisions) - 1 if bad_idx is None else bad_idx
    if good_idx < 0 or hi >= len(revisions) or good_idx >= hi:
        raise ValueError("need good_idx < bad_idx within revisions bounds")

    steps: list[BisectStep] = []
    cache: dict[int, tuple[bool, list[str]]] = {}

    def test(i: int) -> tuple[bool, list[str]]:
        if i not in cache:
            passed, reasons = predicate(revisions[i])
            cache[i] = (passed, reasons)
            steps.append(BisectStep(index=i, rev_id=revisions[i].rev_id, passed=passed, failures=reasons))
        return cache[i]

    lo = good_idx
    g_ok, _ = test(lo)
    b_ok, _ = test(hi)
    if not g_ok:
        raise ValueError(f"baseline good revision {revisions[lo].rev_id!r} already fails")
    if b_ok:
        return BisectResult(culprit=None, last_good=revisions[hi], probes=len(steps), total_revisions=len(revisions), steps=steps, diff_lines=[])

    while lo + 1 < hi:
        mid = (lo + hi) // 2
        ok, _ = test(mid)
        if ok:
            lo = mid
        else:
            hi = mid

    last_good = revisions[lo]
    culprit = revisions[hi]
    diff_lines = diff_prompts(last_good.content, culprit.content, fromfile=last_good.rev_id, tofile=culprit.rev_id)
    return BisectResult(
        culprit=culprit,
        last_good=last_good,
        probes=len(steps),
        total_revisions=len(revisions),
        steps=steps,
        diff_lines=diff_lines,
    )


def diff_prompts(old_text: str, new_text: str, *, fromfile: str = "good", tofile: str = "bad") -> list[str]:
    """Return compact unified diff highlighting added/removed prompt rules."""
    return list(
        difflib.unified_diff(
            old_text.splitlines(),
            new_text.splitlines(),
            fromfile=fromfile,
            tofile=tofile,
            lineterm="",
            n=2,
        )
    )


def load_git_revisions(repo_dir: str | Path, file_path: str, limit: int = 64) -> list[Revision]:
    """Load oldest-to-newest git commits touching ``file_path``."""
    repo = Path(repo_dir).resolve()
    log = subprocess.run(
        ["git", "-C", str(repo), "log", f"-n{limit}", "--reverse", "--format=%H\t%s", "--", file_path],
        capture_output=True,
        text=True,
        check=True,
    )
    revs: list[Revision] = []
    rel = Path(file_path).as_posix()
    for line in log.stdout.splitlines():
        if "\t" not in line:
            continue
        sha, msg = line.split("\t", 1)
        show = subprocess.run(
            ["git", "-C", str(repo), "show", f"{sha}:{rel}"],
            capture_output=True,
            text=True,
            check=True,
        )
        revs.append(Revision(rev_id=sha[:8], message=msg, content=show.stdout))
    return revs
