"""Deterministic prompt and output assertion evaluators (zero runtime deps)."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class AssertionSpec:
    """Offline constraints checked against prompt text or captured output."""

    must_include: tuple[str, ...] = ()
    must_exclude: tuple[str, ...] = ()
    regex_include: tuple[str, ...] = ()
    regex_exclude: tuple[str, ...] = ()
    max_chars: int | None = None
    require_json: bool = False


@dataclass
class CheckResult:
    passed: bool
    failures: list[str] = field(default_factory=list)


def evaluate_assertions(text: str, spec: AssertionSpec) -> CheckResult:
    """Evaluate ``text`` against all rules in ``spec`` deterministically."""
    failures: list[str] = []
    lowered = text.lower()
    for phrase in spec.must_include:
        if phrase.lower() not in lowered:
            failures.append(f"missing required phrase: {phrase!r}")
    for phrase in spec.must_exclude:
        if phrase.lower() in lowered:
            failures.append(f"forbidden phrase present: {phrase!r}")
    for pat in spec.regex_include:
        if not re.search(pat, text, flags=re.MULTILINE):
            failures.append(f"missing regex pattern: /{pat}/")
    for pat in spec.regex_exclude:
        if re.search(pat, text, flags=re.MULTILINE):
            failures.append(f"forbidden regex matched: /{pat}/")
    if spec.max_chars is not None and len(text) > spec.max_chars:
        failures.append(f"character budget exceeded: {len(text)} > {spec.max_chars}")
    if spec.require_json:
        try:
            json.loads(text)
        except ValueError as exc:
            failures.append(f"invalid JSON payload: {exc}")
    return CheckResult(passed=not failures, failures=failures)


def spec_from_dict(raw: dict[str, Any]) -> AssertionSpec:
    return AssertionSpec(
        must_include=tuple(raw.get("must_include") or ()),
        must_exclude=tuple(raw.get("must_exclude") or ()),
        regex_include=tuple(raw.get("regex_include") or ()),
        regex_exclude=tuple(raw.get("regex_exclude") or ()),
        max_chars=raw.get("max_chars"),
        require_json=bool(raw.get("require_json", False)),
    )
