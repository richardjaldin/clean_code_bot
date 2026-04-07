"""Extract fenced code blocks from model markdown output."""

from __future__ import annotations

import re

# Closing fence must be on its own line (optional indent/whitespace only), so inline
# triple backticks inside strings/comments do not terminate the block early.
_CODE_FENCE_RE = re.compile(
    r"```(?:[a-zA-Z0-9_+-]+)?[ \t]*(?:\r?\n)"
    r"(.*?)"
    r"(?:\r?\n)[ \t]*```[ \t]*(?:\r?\n|\Z)",
    re.DOTALL,
)


def extract_first_code_fence(text: str) -> str | None:
    m = _CODE_FENCE_RE.search(text)
    if not m:
        return None
    return m.group(1).strip("\n")
