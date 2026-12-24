# Configuration

<!-- agent-hint
covers: command line options, plugin settings in mycroft.conf, extras, Python use
source: ovos_translate_server/__main__.py, ovos_translate_server/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: http-api.md, detection.md
-->

This page lists what you can set on the server and on the plugins that it loads.

## Command line

```bash
ovos-translate-server \
    --tx-engine ovos-translate-plugin-nllb \
    --detect-engine ovos-lang-detector-plugin-langdetect \
    --host 127.0.0.1 --port 9686
```

| Option | Default | Effect |
|--------|---------|--------|
| `--tx-engine` | required | Entry point name of the translation plugin (group `opm.lang.translate`) |
| `--detect-engine` | none | Entry point name of the detection plugin (group `opm.lang.detect`) |
| `--host` | `0.0.0.0` | Address to bind |
| `--port` | `9686` | TCP port |
| `--mcp` | off | Serve MCP at `/mcp`. It needs the `mcp` extra |

The name to give is the entry point name of the plugin, not the name of its package.
The server stops at start when it cannot load a plugin.

## Plugin settings

The server reads the OpenVoiceOS configuration, for example `~/.config/mycroft/mycroft.conf`.
It gives each plugin one section of that file.

| Plugin | First place | Second place |
|--------|-------------|--------------|
| Translation | `translation.<plugin name>` | `<plugin name>` at the top level |
| Detection | `language_detection.<plugin name>` | `<plugin name>` at the top level |

The server does **not** read the `language` section, where OpenVoiceOS keeps its own plugin settings.
Copy the settings of a plugin to one of the places in the table.

This example selects a larger NLLB model:

```json
{
  "translation": {
    "ovos-translate-plugin-nllb": {
      "model": "nllb-200_1.2B_int8",
      "device": "cpu"
    }
  }
}
```

Each plugin defines its own keys.
Read the keys of this one in [ovos-translate-plugin-nllb](https://github.com/OpenVoiceOS/ovos-translate-plugin-nllb).

## Extras

| Extra | Package it adds | Effect |
|-------|-----------------|--------|
| `mcp` | `fastmcp` | The `--mcp` option works |
| `lang-names` | `langcodes` | With `language-data`, lists of languages give names |

```bash
uv pip install --prerelease=allow "ovos-translate-server[mcp,lang-names]" language-data
```

The LibreTranslate, Azure and Amazon lists of languages use `langcodes` for each name.
`langcodes` reads the names from the `language-data` package, which the extra does not install.
Without one of the two packages, the name is the language code.

## Use from Python

```python
import uvicorn
from ovos_translate_server import start_translate_server

app, engine = start_translate_server(
    "ovos-translate-plugin-nllb",
    detect_engine="ovos-lang-detector-plugin-langdetect",
)
uvicorn.run(app, host="127.0.0.1", port=9686)
```

`start_translate_server()` loads the plugins and returns the FastAPI app and the engine.
It does not start a web server, so run the app yourself.
Pass `enable_mcp=True` to serve MCP.

`create_app(engine, enable_mcp=False)` builds the app from a `TranslateEngineWrapper` that you made.
The wrapper has these members:

| Member | Value |
|--------|-------|
| `tx` | The translation plugin |
| `detect` | The detection plugin, or `None` |
| `plugin_name` | The entry point name of the translation plugin |
| `detect_plugin_name` | The entry point name of the detection plugin, or `None` |
| `langs` | The languages that the translation plugin reports |
| `translate_auto_source(utterance, tgt_lang)` | A translation with no source language given |

---
[Home](index.md) · [Next →](http-api.md)
