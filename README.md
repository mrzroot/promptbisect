# promptbisect

> **Deterministic `git bisect` for AI system prompts, `AGENTS.md`, and instruction files — zero LLM calls required.**

When an AI feature or coding-agent rule silently regresses after dozens of edits to a system prompt or `CLAUDE.md`/`AGENTS.md`, `promptbisect` pinpoints the exact offending commit or JSONL revision in **$O(\log N)$ probes** and prints the minimal unified diff against the last good version.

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
