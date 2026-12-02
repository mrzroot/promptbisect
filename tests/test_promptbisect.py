"""Tests for O(log N) promptbisect over JSONL and real git commit history."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from promptbisect import AssertionSpec, Revision, bisect_revisions, evaluate_assertions
from promptbisect.cli import main


def test_bisect_finds_exact_culprit_in_log_probes() -> None:
    revs = []
    for i in range(1, 17):
        rule = "always use strict v2 mode" if i < 11 else "use legacy_v1 when unsure"
        revs.append(Revision(rev_id=f"v{i:02d}", message=f"rev {i}", content=f"be concise\n{rule}"))
    spec = AssertionSpec(must_include=("be concise",), must_exclude=("legacy_v1",))
    res = bisect_revisions(revs, lambda r: (lambda x: (x.passed, x.failures))(evaluate_assertions(r.content, spec)))
    assert res.culprit is not None
    assert res.culprit.rev_id == "v11"
    assert res.last_good is not None and res.last_good.rev_id == "v10"
    assert res.probes <= 6
    assert any("-always use strict v2 mode" in line for line in res.diff_lines)


def test_cli_git_history_and_jsonl_json_output(tmp_path: Path, capsys) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    for cmd in (
        ["git", "init"],
        ["git", "config", "user.name", "Test"],
        ["git", "config", "user.email", "test@example.com"],
    ):
        subprocess.run(cmd, cwd=repo, check=True, capture_output=True)

    prompt = repo / "SYSTEM.md"
    for i, body in enumerate([
        "Return strict JSON only.\n",
        "Return strict JSON only.\nBe polite.\n",
        "Return prose with markdown.\nBe polite.\n",
        "Return prose with markdown.\nAdd summary.\n",
    ], start=1):
        prompt.write_text(body, encoding="utf-8")
        subprocess.run(["git", "add", "SYSTEM.md"], cwd=repo, check=True, capture_output=True)
        subprocess.run(["git", "commit", "-m", f"step {i}"], cwd=repo, check=True, capture_output=True)

    rc = main(["run", "--repo", str(repo), "--git-file", "SYSTEM.md", "--must-include", "strict JSON", "--json"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["culprit"]["message"] == "step 3"
    assert payload["probes"] <= 4


def test_cli_single_commit_gives_clear_error(tmp_path: Path, capsys) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "SYSTEM.md").write_text("Return strict JSON only.\n", encoding="utf-8")
    for cmd in (
        ["git", "init"],
        ["git", "add", "SYSTEM.md"],
        ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-m", "only"],
    ):
        subprocess.run(cmd, cwd=repo, check=True, capture_output=True)

    rc = main(["run", "--repo", str(repo), "--git-file", "SYSTEM.md", "--must-include", "strict JSON"])
    assert rc == 2
    assert "at least 2 revisions" in capsys.readouterr().err
