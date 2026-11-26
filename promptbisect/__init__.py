"""promptbisect: deterministic O(log N) binary-search regression finder for prompts."""

__version__ = "1.0.0"

from .bisect import BisectResult, Revision, bisect_revisions, diff_prompts
from .checks import AssertionSpec, CheckResult, evaluate_assertions

__all__ = [
    "__version__",
    "AssertionSpec",
    "BisectResult",
    "CheckResult",
    "Revision",
    "bisect_revisions",
    "diff_prompts",
    "evaluate_assertions",
]
