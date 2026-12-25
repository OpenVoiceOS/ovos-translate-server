# Native HTTP API

<!-- agent-hint
covers: the native routes, how to encode text, error replies
source: ovos_translate_server/__init__.py, ovos_translate_server/utcp.py
generated: no
verify: python3 docs/check_examples.py
see: detection.md, api-compatibility.md
-->

These routes are the interface of the server itself.
Each one is a `GET` request with no authentication.

| Method | Path | Answer |
|--------|------|--------|
| GET | `/status` | JSON: `plugin` and `langs` |
| GET | `/translate/{tgt_lang}/{utterance}` | Translation, as plain text |
| GET | `/translate/{src_lang}/{tgt_lang}/{utterance}` | Translation, as plain text |
| GET | `/detect/{utterance}` | Language code, as plain text |
| GET | `/classify/{utterance}` | JSON: a score for each language |
| GET | `/utcp` | JSON: the [UTCP manual](ai-agents.md) |

The app also has the standard FastAPI pages: `/docs` and `/openapi.json`.

## Send the text

Put the text in the last part of the path, percent-encoded.

```bash
curl http://localhost:9686/translate/en/bom%20dia
curl http://localhost:9686/translate/pt/en/bom%20dia
curl http://localhost:9686/classify/bom%20dia
```

To translate with no source language, you can also use `auto` as `src_lang`:

```bash
curl http://localhost:9686/translate/auto/en/bom%20dia
```

A text that holds `/` needs the route with a source language, or `auto`.
On `/translate/{tgt_lang}/{utterance}` the server reads a part of such a text as a language code.
The `/detect` and `/classify` routes accept `/`.

## Status

`/status` gives the name of the translation plugin and the languages that it reports.
A plugin that reports no languages gives an empty list.
`ovos-google-translate-plugin` is such a plugin.

## Errors

A plugin that raises an error gives one of these replies:

| Error raised | HTTP status | Meaning |
|--------------|-------------|---------|
| `ValueError` | 400 | The server cannot serve this request, for example an unknown language |
| `RuntimeError` | 503 | The request is correct, but the plugin cannot serve it |

The body of a 400 or 503 reply is JSON with `error`, the name of the error, and `detail`, its message.
Any other error gives a 500 reply.

A translation with no source language catches an error of the detection plugin.
[Language detection](detection.md#translation-with-no-source-language) tells what the server does then.

The server sends CORS headers that allow every origin.

---
[← Prev](configuration.md) · [Home](index.md) · [Next →](detection.md)
