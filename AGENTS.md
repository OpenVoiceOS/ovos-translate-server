# AGENTS.md

`ovos-translate-server` is a FastAPI server that loads one OVOS translation plugin and,
optionally, one language detection plugin, and serves them over HTTP, UTCP and MCP.

## Map

| Path | Content |
|------|---------|
| `ovos_translate_server/__init__.py` | `TranslateEngineWrapper`, `create_app()`, native routes, error handlers |
| `ovos_translate_server/__main__.py` | Command line of `ovos-translate-server` |
| `ovos_translate_server/routers/` | One vendor-compatible router for each file, each with its own prefix |
| `ovos_translate_server/utcp.py` | UTCP manual and `GET /utcp` |
| `ovos_translate_server/mcp_server.py` | MCP tools, `mount_mcp()`, standalone process |
| `ovos_translate_server/utcp_manual.py` | Deprecated import path for `utcp.py` |
| `ovos_translate_server/version.py` | Written by the release workflow. Do not edit |
| `test/unittests/`, `test/test_fastapi_base.py` | Tests with mocked plugins |
| `test/end2end/` | Tests against a running app with stub plugins and vendor clients |
| `examples/` | One client script for each vendor and one for the native routes |
| `Dockerfile`, `docker-compose.yml`, `config/mycroft.conf` | Image that runs the client plugin as the engine |
| `docs/` | User documentation. `docs/index.md` gives the reading order |

## Setup, test, lint

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[mcp,test]'
.venv/bin/pytest test
ruff check .
python3 docs/check_examples.py
```

| Workflow | What it runs |
|----------|--------------|
| `.github/workflows/build_tests.yml` | Build, install with the `mcp,test` extras, `pytest test` |
| `.github/workflows/coverage.yml` | Coverage of `test/unittests` with the `test` extra |
| `.github/workflows/lint.yml` | The shared lint workflow (`ruff check`) |
| `.github/workflows/license_tests.yml` | License check of the dependencies |
| `.github/workflows/pip_audit.yml` | Audit of the dependencies |

## Rules that the tests enforce

- A plugin `ValueError` is a 400 reply and a `RuntimeError` is a 503 reply, each with JSON
  `error` and `detail` (`test/unittests/test_error_responses.py`).
- `/detect` and the `/translate` routes answer plain text, not JSON
  (`test/unittests/test_plain_text_replies.py`).
- The native routes accept a newline in the text (`test/unittests/test_newline_in_text.py`).
- A text with `/` works on the three-part translate route and in the UTCP tools
  (`test/unittests/test_text_with_slash.py`).
- The server reads plugin settings from `translation.<name>`, `language_detection.<name>` or
  `<name>` (`test/unittests/test_plugin_config_resolution.py`).
- MCP is off unless `enable_mcp` or `--mcp` asks for it (`test/test_fastapi_base.py`).

## When you change the code

- A new route, option, tool or vendor prefix needs its row in `docs/`.
  `docs/check_examples.py` compares those rows with the source.
- A new router needs a unique prefix: two vendor APIs can define the same path.
- Target the `dev` branch.
