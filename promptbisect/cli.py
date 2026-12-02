"""CLI entry point for promptbisect."""

from __future__ import annotations

import argparse
import json
import shlex
import subprocess
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any

from . import __version__
from .bisect import Revision, bisect_revisions, diff_prompts, load_git_revisions
from .checks import AssertionSpec, evaluate_assertions, spec_from_dict


def _load_revisions_jsonl(path: Path) -> list[Revision]:
    revs: list[Revision] = []
    for i, raw in enumerate(path.read_text(encoding="utf-8").splitlines()):
        line = raw.strip()
        if not line:
            continue
        row = json.loads(line)
        revs.append(
            Revision(
                rev_id=str(row.get("rev_id") or row.get("id") or f"r{i+1}"),
                message=str(row.get("message") or row.get("note") or ""),
                content=str(row.get("content") or row.get("prompt") or ""),
                output=row.get("output"),
            )
        )
    return revs


def _make_predicate(spec: AssertionSpec, eval_cmd: str | None) -> Any:
    def _check(rev: Revision) -> tuple[bool, list[str]]:
        subject = rev.output if rev.output is not None else rev.content
        if eval_cmd:
            proc = subprocess.run(
                shlex.split(eval_cmd),
                input=rev.content,
                capture_output=True,
                text=True,
            )
            if proc.returncode != 0:
                return False, [f"eval command exited {proc.returncode}: {proc.stderr.strip() or 'failed'}"]
            subject = proc.stdout
        res = evaluate_assertions(subject, spec)
        return res.passed, res.failures

    return _check


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="promptbisect", description="Binary-search regression finder for prompt revisions.")
    p.add_argument("--version", action="version", version=f"promptbisect {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    run_p = sub.add_parser("run", help="bisect prompt revisions from a git file or JSONL trace")
    src = run_p.add_mutually_exclusive_group(required=True)
    src.add_argument("--git-file", help="git-tracked prompt file to bisect across commit history")
    src.add_argument("--jsonl", help="JSONL file of {rev_id, message, content, output?}")
    run_p.add_argument("--repo", default=".", help="git repository path (default: .)")
    run_p.add_argument("--spec", help="JSON assertion file ({must_include, must_exclude, regex_include, regex_exclude, max_chars, require_json})")
    run_p.add_argument("--must-include", action="append", default=[])
    run_p.add_argument("--must-exclude", action="append", default=[])
    run_p.add_argument("--max-chars", type=int)
    run_p.add_argument("--cmd", dest="eval_cmd", help="external evaluator reading prompt on stdin")
    run_p.add_argument("--json", action="store_true", help="emit machine-readable JSON result")

    diff_p = sub.add_parser("diff", help="show semantic unified diff between two prompt files")
    diff_p.add_argument("good_file")
    diff_p.add_argument("bad_file")
    diff_p.add_argument("--json", action="store_true")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.cmd == "diff":
        g = Path(args.good_file).read_text(encoding="utf-8")
        b = Path(args.bad_file).read_text(encoding="utf-8")
        lines = diff_prompts(g, b, fromfile=args.good_file, tofile=args.bad_file)
        if args.json:
            print(json.dumps({"good": args.good_file, "bad": args.bad_file, "diff": lines}, ensure_ascii=False, indent=2))
        else:
            print("\n".join(lines) or "no differences")
        return 0

    spec_raw: dict[str, Any] = {}
    if args.spec:
        spec_raw = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    if args.must_include:
        spec_raw["must_include"] = list(spec_raw.get("must_include", ())) + args.must_include
    if args.must_exclude:
        spec_raw["must_exclude"] = list(spec_raw.get("must_exclude", ())) + args.must_exclude
    if args.max_chars is not None:
        spec_raw["max_chars"] = args.max_chars
    spec = spec_from_dict(spec_raw)

    revs = load_git_revisions(args.repo, args.git_file) if args.git_file else _load_revisions_jsonl(Path(args.jsonl))
    try:
        result = bisect_revisions(revs, _make_predicate(spec, args.eval_cmd))
    except ValueError as exc:
        print(f"promptbisect: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(asdict(result), ensure_ascii=False, indent=2))
        return 0 if result.culprit is not None else 1

    if result.culprit is None:
        print(f"no regression found across {result.total_revisions} revisions ({result.probes} probes)")
        return 0
    print(f"culprit: {result.culprit.rev_id}  ({result.culprit.message})")
    print(f"probes : {result.probes} / {result.total_revisions} revisions (last good: {result.last_good.rev_id if result.last_good else '-'})")
    if result.diff_lines:
        print("\n".join(result.diff_lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
