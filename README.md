# coding-harness

A local coding agent that drives Google Gemini with function calling. You type a request; the model inspects the working directory, edits files, runs shell commands, and searches the web until it can answer or make the change.

The agent is a thin loop around a small set of tools. Tool implementations are independent of the Gemini client. The model never receives an absolute working-directory path; every file and shell path is resolved inside a jail relative to the directory you start from.

## Requirements

- Python 3.12 or newer
- [uv](https://docs.astral.sh/uv/) for the environment and dependencies
- A Google Gemini API key
- [ripgrep](https://github.com/BurntSushi/ripgrep) (`rg`) on `PATH` for `glob` and `grep`

`web_search` talks to DuckDuckGo’s HTML endpoint. It does not need a second API key.

## Configuration

Copy the example environment file and set your key. `.env` is gitignored; `.env.example` is not.

```bash
cp .env.example .env
```

`.env.example` contains:

```
GEMINI_API_KEY=your_gemini_api_key_here
```

Replace the placeholder with a key from [Google AI Studio](https://aistudio.google.com/apikey). `python-dotenv` loads `.env` from the current working directory when the process starts.

## Install

From the repository root:

```bash
uv sync
```

That creates `.venv` and installs `google-genai` and `python-dotenv` as declared in `pyproject.toml`.

## Run

The entry point is `litecode/src/main.py`. Imports are local to that directory, so either start there or put `litecode/src` on `PYTHONPATH`.

**Recommended** (loads the root `.env`, tools operate on the repository):

```bash
PYTHONPATH=litecode/src uv run python litecode/src/main.py
```

From `litecode/src` (put `.env` in that directory, or the process will not see the root file):

```bash
cd litecode/src
uv run --project ../.. python main.py
```

The program prompts `Enter you prompt:`. Type a task and press Enter. Examples:

- `List the Python files under litecode/src/tools and summarize what each one does.`
- `Fix the failing tests in litecode/tests/test_edit.py.`
- `What is the current Gemini generateContent rate limit for the free tier?`

The agent may call tools for up to 20 turns. When the model returns plain text instead of a function call, that text is printed and the process exits.

### Verbose mode

```bash
PYTHONPATH=litecode/src uv run python litecode/src/main.py --verbose
```

Verbose output prints the user prompt, token counts for each model call, and the full argument dict for every tool invocation. Without the flag, only the tool name is logged (`- Calling function: read`).

## How the loop works

1. The user prompt is sent to `gemini-3.5-flash-lite` with a system instruction and the seven tool schemas.
2. A sliding-window limiter records the call (15 requests per 60 seconds). HTTP 429 / `RESOURCE_EXHAUSTED` is retried up to three times with `Retry-After` or 10s / 20s / 30s backoff.
3. If the response contains function calls, each one is dispatched in `call_function.py` and the result is appended to the conversation as a function response.
4. Independent tools can be requested in the same turn. File and shell tools receive the working directory automatically; `web_search` does not.
5. If there are no function calls, `response.text` is printed and the loop stops.

The working directory injected into tools is `"."` (the process cwd). Change directory before launching the agent to point it at a different tree.

## Tools

| Name | Purpose | Notes |
| --- | --- | --- |
| `list` | Directory listing | Name, file vs directory, size. Caps at 100 entries. |
| `glob` | File names matching a glob | Uses ripgrep `--files`. Hidden files included; `.git` excluded. Caps at 100 paths. |
| `grep` | Regex over file contents | Returns `path:line:text`. Optional `include` glob. Caps at 100 hits. |
| `read` | Read a text file | Numbered lines (`N: text`). Default 200 lines per call; 2000-character line cap; 50 KiB page cap. Binary files are rejected. Use `offset` to page. |
| `edit` | Create or patch a file | Empty `old_string` creates a new file. Otherwise exact string replace. Multiple matches require `replace_all=true` or a unique snippet. Line endings of the existing file are preserved. |
| `bash` | Run `bash -c` | Default timeout 30s, max 120s. Timeout kills the process group. Output over 10,000 characters is truncated from the end. Non-zero exit is returned, not raised. Each call is a new process; `cwd` does not persist. |
| `web_search` | Web search | Up to 5 DuckDuckGo results: title, URL, snippet. |

The system prompt tells the model to prefer `read` / `list` / `glob` / `grep` over `cat` / `ls` / `find` / `grep` in the shell, to read before editing, and to verify edits with `bash` (for example `python -m pytest`).

Schemas live in `litecode/src/tools/schema.py`. Implementations live beside them (`read.py`, `edit.py`, `bash.py`, `navigation.py`, `web_search.py`).

## Filesystem boundary

`tools/paths.py` resolves every path against the working directory and rejects anything that is not `relative_to` that root. That applies to `list`, `glob`, `grep`, `read`, `edit`, and the `cwd` of `bash`. A request to read `../secrets` from inside the jail returns an error instead of escaping.

This is a path jail, not a sandbox. `bash` can still run arbitrary commands inside that tree (and anything those commands can reach through the network or other system interfaces). Do not point the agent at a directory you are not willing to change.

## Rate limiting

`litecode/src/rate_limit.py` implements two layers:

- **Client-side sliding window:** at most 15 `generate_content` calls in any 60-second window. Further calls wait until the oldest timestamp leaves the window.
- **Server-side 429 handling:** if Gemini returns 429 or `RESOURCE_EXHAUSTED`, the client sleeps for `Retry-After` when present, otherwise 10s, 20s, then 30s, and retries (maximum three retries). Other exceptions propagate immediately.

## Tests

Tests are `unittest` modules under `litecode/tests`. Each test file puts `litecode/src` on `sys.path`. Web search tests mock HTTP; they do not hit the network.

```bash
PYTHONPATH=litecode/src python -m unittest discover -s litecode/tests -v
```

Or via uv from the repository root:

```bash
uv run python -m unittest discover -s litecode/tests -v
```

`glob` and `grep` tests require `rg` on `PATH`.

## Layout

```
.
├── .env.example              # template for GEMINI_API_KEY
├── pyproject.toml            # project metadata and dependencies
├── litecode/
│   ├── src/
│   │   ├── main.py           # CLI, system prompt, agent loop
│   │   ├── call_function.py  # name → tool dispatch
│   │   ├── rate_limit.py     # sliding window and 429 retries
│   │   └── tools/
│   │       ├── schema.py     # Gemini function declarations
│   │       ├── paths.py      # working-directory jail
│   │       ├── navigation.py # list, glob, grep
│   │       ├── read.py
│   │       ├── edit.py
│   │       ├── bash.py
│   │       └── web_search.py
│   └── tests/
└── README.md
```

## Limitations

- The model name is hardcoded (`gemini-3.5-flash-lite`).
- The agent stops after 20 tool-using turns even if the task is unfinished.
- `bash` has no command allowlist and no persistent shell.
- `glob` and `grep` fail if ripgrep is not installed.
- `web_search` depends on DuckDuckGo HTML markup and may return no results if that page changes.
