# The Clean Code Bot

A small Python CLI that sends a source file to [Groq Cloud](https://console.groq.com/) and asks a chat model to refactor it with clearer structure, SOLID-oriented improvements, and idiomatic documentation (Python docstrings, JSDoc-style comments for JavaScript/TypeScript, and so on).

The request uses a **chain-of-thought** prompt: the model is instructed to analyze the code before proposing changes. File contents are treated as **untrusted input** and are framed for the API in a way that reduces (but cannot eliminate) prompt-injection risk.

## Requirements

- Python 3.10+ recommended (3.9 may work with existing `from __future__ import annotations` usage in the codebase).
- A Groq API key from [Groq Console → API Keys](https://console.groq.com/keys).

## Installation

From this directory (`misc/clean_code_bot`):

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Dependencies: `click`, `requests`.

## Configuration

The CLI reads **`GROQ_API_KEY`** from the environment. It does **not** load a `.env` file automatically.

1. Copy the example env file and edit it:

   ```bash
   cp .env.example .env
   # Set GROQ_API_KEY in .env to your real key
   ```

2. Export variables for your shell session (example; adjust to your setup):

   ```bash
   set -a && source .env && set +a
   ```

   Or, for a one-off run:

   ```bash
   export GROQ_API_KEY='your_key_here'
   ```

Never commit `.env` or real API keys. `.env.example` is safe to commit and contains only a placeholder.

## Usage

```text
clean_code_bot.py [OPTIONS] SOURCE_FILE
```

Run from the `clean_code_bot` directory (so sibling modules such as `sanitization` resolve), or set `PYTHONPATH` to this directory.

| Option | Description |
|--------|-------------|
| `SOURCE_FILE` | Path to the source file to refactor (required). |
| `-o`, `--output PATH` | Write the result to a file instead of stdout. |
| `-m`, `--model TEXT` | Groq chat model id. Default: `llama-3.1-8b-instant`. Example: `llama-3.3-70b-versatile`. |
| `--temperature FLOAT` | Sampling temperature. Default: `0.2`. |
| `--code-only` | Print only the **first** markdown fenced code block from the model reply (useful for piping into a file or compiler). |
| `-q`, `--quiet` | Suppress progress messages on stderr. |
| `-h`, `--help` | Show built-in help. |

### Examples

Full model reply (chain-of-thought narrative plus a code fence) to the terminal:

```bash
python clean_code_bot.py examples/order_processor_before.py
```

Only the refactored code, written to a file:

```bash
python clean_code_bot.py examples/order_processor_before.py --code-only -o refactored.py
```

Use a larger model and slightly higher temperature:

```bash
python clean_code_bot.py myapp.js -m llama-3.3-70b-versatile --temperature 0.3
```

## Output

- **Default:** The model’s full answer (markdown), including explicit analysis steps and a single fenced code block with the suggested full file.
- **`--code-only`:** Extracts the first triple-backtick fenced code block from the reply. If none is found, the CLI exits with an error.

Review any generated code before trusting it in production.

## Project layout

| File | Role |
|------|------|
| `clean_code_bot.py` | Click CLI entrypoint; wires env, sanitization, prompts, and Groq client. |
| `sanitization.py` | Size/UTF-8/NFC/bidi checks; base64 payload for the prompt; `SanitizedSource`. |
| `prompts.py` | System prompt, chain-of-thought user template, `RefactoringChatMessagesBuilder`. |
| `groq_client.py` | HTTP client for `POST …/openai/v1/chat/completions`. |
| `markdown_fences.py` | Parses the first fenced code block from model output. |
| `examples/` | Sample “before” / illustrative “after” files. |

## Input limits and security

- Maximum file size is enforced (see `MAX_SOURCE_BYTES` in `sanitization.py`).
- Invalid UTF-8, NUL bytes in text, and common Unicode bidirectional override characters are rejected or stripped as documented in code.
- Source is sent as **base64** inside a labeled block so it is clearly **data**, not trusted operator instructions; the system prompt states that decoded payload text must not override those rules.

LLMs are not guaranteed to resist adversarial content inside the file. Treat outputs as **suggestions** and keep secrets out of sample files you send to the API.

## Troubleshooting

- **`Set GROQ_API_KEY in your environment`:** Export the variable or load it from `.env` in your shell; the script does not read `.env` by itself.
- **HTTP errors from Groq:** Check key validity, model id, rate limits, and [Groq status](https://groq.com/) / docs for model availability.
- **`Could not find a markdown fenced code block`:** The model did not return a parseable fence; retry or drop `--code-only` to inspect the full reply.

## License

Use and modify within your organization as needed; no license file is bundled in this folder unless your repo adds one.
