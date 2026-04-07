"""Read and validate untrusted source files before prompt assembly."""

from __future__ import annotations

import base64
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Final

MAX_SOURCE_BYTES: Final[int] = 384 * 1024

# Characters often used for visual spoofing / prompt smuggling in pasted “code”.
_BIDI_TRANSLATION = dict.fromkeys(
    map(
        ord,
        (
            "\u202a",
            "\u202b",
            "\u202c",
            "\u202d",
            "\u202e",
            "\u2066",
            "\u2067",
            "\u2068",
            "\u2069",
            "\u200e",
            "\u200f",
        ),
    ),
    None,
)

_EXTENSION_TO_LANGUAGE: Final[dict[str, str]] = {
    ".py": "python",
    ".js": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".jsx": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".rb": "ruby",
    ".go": "go",
    ".rs": "rust",
    ".java": "java",
    ".kt": "kotlin",
    ".swift": "swift",
    ".cs": "csharp",
    ".php": "php",
    ".c": "c",
    ".h": "c",
    ".cpp": "cpp",
    ".cc": "cpp",
    ".hpp": "cpp",
    ".sh": "bash",
    ".bash": "bash",
    ".zsh": "bash",
}


class SourceValidationError(ValueError):
    """Raised when input bytes cannot be accepted as source text."""


@dataclass(frozen=True)
class SanitizedSource:
    """Validated UTF-8 source and metadata used only for safe prompt assembly."""

    original_path: Path
    text: str
    language_hint: str
    payload_b64: str
    byte_length: int


class LanguageHintResolver:
    """Maps file paths to a markdown fence language hint for the model."""

    def __init__(self, mapping: dict[str, str] | None = None) -> None:
        self._mapping = mapping if mapping is not None else _EXTENSION_TO_LANGUAGE

    def hint_for_path(self, path: Path) -> str:
        return self._mapping.get(path.suffix.lower(), "plaintext")


class SourceSanitizer:
    """Loads paths as bytes, validates constraints, and produces a base64 prompt payload."""

    def __init__(
        self,
        *,
        max_bytes: int = MAX_SOURCE_BYTES,
        language_resolver: LanguageHintResolver | None = None,
    ) -> None:
        self._max_bytes = max_bytes
        self._languages = language_resolver or LanguageHintResolver()

    def sanitize(self, path: Path) -> SanitizedSource:
        """
        Read and validate file contents as untrusted data.

        - Enforces maximum size.
        - Strict UTF-8 decoding (rejects invalid sequences).
        - Strips bidirectional override characters.
        - Normalizes Unicode to NFC to reduce homoglyph confusion.
        - Packages content as base64 so it is not inlined as raw prompt instructions.
        """
        raw = path.read_bytes()
        if len(raw) > self._max_bytes:
            raise SourceValidationError(
                f"File too large ({len(raw)} bytes). Maximum allowed is {self._max_bytes} bytes."
            )
        if len(raw) == 0:
            raise SourceValidationError("File is empty.")

        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise SourceValidationError("File must be valid UTF-8 text.") from exc

        text = unicodedata.normalize("NFC", text)
        text = text.translate(_BIDI_TRANSLATION)

        if "\x00" in text:
            raise SourceValidationError(
                "Source contains NUL bytes; refusing to process."
            )

        payload_b64 = base64.b64encode(text.encode("utf-8")).decode("ascii")
        lang = self._languages.hint_for_path(path)
        return SanitizedSource(
            original_path=path,
            text=text,
            language_hint=lang,
            payload_b64=payload_b64,
            byte_length=len(raw),
        )


def validate_and_sanitize_source(path: Path) -> SanitizedSource:
    """Convenience wrapper using default limits and language mapping."""
    return SourceSanitizer().sanitize(path)
