# Language detection

<!-- agent-hint
covers: which routes use the detection plugin and what happens without one
source: ovos_translate_server/__init__.py, ovos_translate_server/routers/, ovos_translate_server/mcp_server.py
generated: no
verify: python3 docs/check_examples.py
see: http-api.md, language-codes.md
-->

A detection plugin finds the language of a text.
You load one with `--detect-engine`.

## Without a detection plugin

The server then calls `detect()` and `detect_probs()` on the translation plugin.
The base class of a translation plugin does not define these two methods.
`ovos-translate-plugin-nllb` and `ovos-google-translate-plugin` do not define them.
With such a plugin, load a detection plugin.
Without one, `/detect`, `/classify`, the LibreTranslate `/detect` route and the MCP tool `detect_language` fail.
The DeepL route answers `UND` for the language, and the Google, Azure and Amazon routes answer `und`.

```bash
uv pip install --prerelease=allow ovos-lang-detector-classics-plugin langdetect
ovos-translate-server --tx-engine ovos-translate-plugin-nllb \
    --detect-engine ovos-lang-detector-plugin-langdetect
```

## Translation with no source language

Some translation plugins need the source language. NLLB is one.

With a detection plugin, the server detects the source first on the native routes and in the MCP tool `translate`.
This applies when the request gives no source language.
On the native routes, it also applies when the source language is `auto`.
The server then gives both languages to the translation plugin.
If detection fails or gives nothing, the plugin gets no source language.

The MCP tool gives `auto` to the translation plugin as a language code.

The vendor-compatible routes do **not** use this step.
When a client gives no source language there, the translation plugin gets none.
With NLLB, give the source language on those routes.

## What each route calls

| Route | Method | Field in the reply |
|-------|--------|--------------------|
| Native `/detect` | `detect` | the whole reply |
| Native `/classify` | `detect_probs` | the whole reply |
| MCP `detect_language` | `detect` | the whole reply |
| LibreTranslate `/detect` | `detect_probs` | list of `language` and `confidence`, highest first |
| DeepL `/v2/translate` | `detect` | `detected_source_language` |
| Google translate and detect | `detect_probs` | `detectedSourceLanguage`, or `language` and `confidence` |
| Azure translate and detect | `detect_probs` | `detectedLanguage`, or `language` and `score` |
| Amazon translate | `detect` | `SourceLanguageCode` |
| DeepLX | none | no language in the reply |
| Lingva | none | no language in the reply |

The DeepL, Google, Azure and Amazon translate routes detect only when the request gives no source language.

A detection plugin must implement `LanguageDetector` from `ovos_plugin_manager.templates.language`:

```python
class LanguageDetector:
    def detect(self, text: str) -> str: ...
    def detect_probs(self, text: str) -> dict: ...  # {language code: score}
```

---
[← Prev](http-api.md) · [Home](index.md) · [Next →](api-compatibility.md)
