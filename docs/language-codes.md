# Language codes

<!-- agent-hint
covers: the change that each route makes to a language code before the plugin gets it
source: ovos_translate_server/routers/, ovos_translate_server/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: api-compatibility.md, detection.md
-->

The server has no language list of its own.
The translation plugin decides which codes it accepts.
Some routes change a code before the plugin gets it.

| Routes | Lowercases the request codes | Value that means "detect the source" |
|--------|------------------------------|--------------------------------------|
| Native | no | `auto` as `src_lang`, or no `src_lang` part |
| DeepL | yes | no `source_lang` field |
| DeepLX | yes | `auto` in any case, or no `source_lang` field |
| LibreTranslate | no | `auto`, or no `source` field |
| Lingva | yes | `auto` in any case |
| Google | no | no `source` field |
| Azure | no | no `from` parameter |
| Amazon | no | `auto`, or no `SourceLanguageCode` field |

Codes in a reply:

- DeepL writes `detected_source_language` in uppercase.
- Azure writes each target code, `to`, in uppercase.
- The other routes write a code as the request or the plugin gave it.

To see the codes that the loaded plugin reports, ask the server:

```bash
curl http://localhost:9686/status
```

An empty list means that the plugin reports none.
It does not mean that the plugin accepts no language.

---
[← Prev](api-compatibility.md) · [Home](index.md) · [Next →](ai-agents.md)
