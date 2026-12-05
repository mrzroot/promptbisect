<p align="center"><a href="https://mrzroot.github.io/showcase/promptbisect/"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/assets/mrz-banner-dark.svg"><img src=".github/assets/mrz-banner-light.svg" alt="promptbisect (پرامپت‌بایسکت): Prompt regression bisector" width="100%"></picture></a></p>

# promptbisect

> **Deterministic `git bisect` for AI system prompts, `AGENTS.md`, and instruction files — zero LLM calls required.**

When an AI feature or coding-agent rule silently regresses after dozens of edits to a system prompt or `CLAUDE.md`/`AGENTS.md`, `promptbisect` pinpoints the exact offending commit or JSONL revision in **$O(\log N)$ probes** and prints the minimal unified diff against the last good version.

## Walk through an investigation

[Open the revision timeline](https://mrzroot.github.io/promptbisect/#timeline) to follow endpoint and midpoint probes on a synthetic 16-revision prompt history. Change the failure boundary to see a different path or choose an all-passing sample. Binary search assumes the revisions pass up to one boundary and fail afterward.

## Install & Usage

```bash
pip install git+https://github.com/mrzroot/promptbisect
```

```bash
# Bisect a git-tracked prompt file against deterministic checks
promptbisect run --git-file prompts/system.md --must-include "strict JSON" --must-exclude "markdown"

# Or bisect a JSONL archive with a JSON assertion spec or custom evaluator
promptbisect run --jsonl trace.jsonl --spec assertions.json --json

# Compare last good vs culprit prompt revisions
promptbisect diff prompt_good.md prompt_bad.md
```

- **Zero runtime dependencies** (Python 3.9+ stdlib only)
- **Live Demo:** https://mrzroot.github.io/promptbisect/
- **License:** MIT · **Author:** Mohammadreza Zare ([mrzroot](https://github.com/mrzroot))
