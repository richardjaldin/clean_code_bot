#!/usr/bin/env python3
"""
The Clean Code Bot — CLI tool that sends source files to Groq Cloud for
refactoring guidance with a chain-of-thought prompt and injection-hardened
payload handling.

See README.md in this package directory for installation, environment
variables, CLI options, architecture, and security notes.
"""

from __future__ import annotations

import os
from pathlib import Path

import click

from groq_client import GroqChatClient, GroqClientError
from markdown_fences import extract_first_code_fence
from prompts import RefactoringChatMessagesBuilder
from sanitization import SourceValidationError, validate_and_sanitize_source

DEFAULT_MODEL: str = "llama-3.1-8b-instant"
ENV_API_KEY: str = "GROQ_API_KEY"


@click.command(context_settings={"help_option_names": ["-h", "--help"]})
@click.argument(
    "source_file",
    type=click.Path(exists=True, dir_okay=False, readable=True, path_type=Path),
)
@click.option(
    "--output",
    "-o",
    type=click.Path(path_type=Path),
    help="Write the model output (or extracted code with --code-only) to this path.",
)
@click.option(
    "--model",
    "-m",
    default=DEFAULT_MODEL,
    show_default=True,
    help="Groq chat model id (e.g. llama-3.3-70b-versatile).",
)
@click.option(
    "--temperature",
    type=float,
    default=0.2,
    show_default=True,
    help="Sampling temperature for the completion.",
)
@click.option(
    "--code-only",
    is_flag=True,
    help="Print only the first markdown fenced code block from the response.",
)
@click.option(
    "--quiet",
    "-q",
    is_flag=True,
    help="Suppress stderr progress line.",
)
def main(
    source_file: Path,
    output: Path | None,
    model: str,
    temperature: float,
    code_only: bool,
    quiet: bool,
) -> None:
    """Send SOURCE_FILE to Groq Cloud and print a refactored, documented version (CoT + code)."""
    api_key = os.environ.get(ENV_API_KEY)
    if not api_key or not api_key.strip():
        raise click.ClickException(
            f"Set {ENV_API_KEY} in your environment to your Groq API key."
        )

    if not quiet:
        click.echo(f"Reading and sanitizing: {source_file}", err=True)

    try:
        sanitized = validate_and_sanitize_source(source_file)
    except SourceValidationError as exc:
        raise click.ClickException(str(exc)) from exc

    message_builder = RefactoringChatMessagesBuilder()
    messages = message_builder.build_from_sanitized(sanitized)

    if not quiet:
        click.echo(
            f"Calling Groq model={model!r} ({sanitized.byte_length} bytes input)...",
            err=True,
        )

    client = GroqChatClient(api_key.strip())
    try:
        completion = client.complete_chat(
            model=model,
            messages=messages,
            temperature=temperature,
        )
    except GroqClientError as exc:
        raise click.ClickException(str(exc)) from exc

    if code_only:
        extracted = extract_first_code_fence(completion)
        if extracted is None:
            raise click.ClickException(
                "Could not find a markdown fenced code block in the model response."
            )
        out_text = extracted
    else:
        out_text = completion

    if output is not None:
        output.write_text(out_text, encoding="utf-8")
        if not quiet:
            click.echo(f"Wrote: {output}", err=True)
    else:
        click.echo(out_text)


if __name__ == "__main__":
    main()
