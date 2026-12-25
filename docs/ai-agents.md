# AI agents: MCP and UTCP

<!-- agent-hint
covers: the MCP server and the UTCP manual, client setup, tools
source: ovos_translate_server/mcp_server.py, ovos_translate_server/utcp.py, test/end2end/test_e2e_mcp_utcp.py
generated: no
verify: python3 docs/check_examples.py
see: http-api.md, custom-container.md
-->

An AI agent can translate text and detect a language through this server.
Choose the protocol that your agent speaks.

- **MCP.** The server serves MCP at `/mcp` when you start it with `--mcp` and the `mcp` extra.
- **UTCP.** The server always serves a manual at `GET /utcp`. The agent then calls the HTTP routes itself.

## Start the server

```bash
uv pip install --prerelease=allow "ovos-translate-server[mcp]" \
    ovos-google-translate-plugin ovos-lang-detector-classics-plugin langdetect
ovos-translate-server --host 127.0.0.1 --mcp \
    --tx-engine ovos-google-translate-plugin \
    --detect-engine ovos-lang-detector-plugin-langdetect
```

`ovos-google-translate-plugin` sends the text to a Google service.
The `langdetect` detector needs no network service.
Any translation plugin and detection plugin work in the same way.

## MCP clients

### Claude Code

```bash
claude mcp add --transport http ovos-translate http://localhost:9686/mcp
```

### Claude Desktop

Claude Desktop can reach an HTTP server through the `mcp-remote` package, which needs Node.js.
Add this entry to `claude_desktop_config.json`, then start Claude Desktop again.

```json
{
  "mcpServers": {
    "ovos-translate": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "http://localhost:9686/mcp"]
    }
  }
}
```

### opencode

Add this entry to `opencode.json`:

```json
{
  "mcp": {
    "ovos-translate": {
      "type": "remote",
      "url": "http://localhost:9686/mcp",
      "enabled": true
    }
  }
}
```

### Mistral Vibe

Add this entry to `~/.vibe/config.toml`:

```toml
[[mcp_servers]]
name = "ovos-translate"
transport = "streamable-http"
url = "http://localhost:9686/mcp"
```

### Your own Python client

```bash
uv pip install "mcp>=2.3.0"
```

```python
import asyncio

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


async def main():
    async with streamable_http_client("http://localhost:9686/mcp") as streams:
        async with ClientSession(streams[0], streams[1]) as session:
            await session.initialize()
            result = await session.call_tool(
                "translate", {"text": "good morning", "target_lang": "de"})
            print(result.content[0].text)


asyncio.run(main())
```

## UTCP client

```bash
uv pip install "utcp>=1.2.0" "utcp-http>=1.1.14"
```

```python
import asyncio

from utcp.data.utcp_client_config import UtcpClientConfig
from utcp.utcp_client import UtcpClient


async def main():
    client = await UtcpClient.create(config=UtcpClientConfig(manual_call_templates=[{
        "name": "ovos_translate",
        "call_template_type": "http",
        "url": "http://localhost:9686/utcp",
        "http_method": "GET",
    }]))
    print(await client.call_tool("ovos_translate.translate",
                                 {"tgt_lang": "pt", "utterance": "good morning"}))


asyncio.run(main())
```

Keep `ovos_translate` as the manual name, so that the tool names match the table below.

## OpenVoiceOS agents

[ovos-tool-adapters](https://github.com/OpenVoiceOS/ovos-tool-adapters) has two toolbox plugins that reach this server.
Install the one that you need, with its extra.
The stable release, 0.1.2, uses older client APIs of MCP and UTCP, so allow prereleases:

```bash
uv pip install --prerelease=allow "ovos-tool-adapters[mcp]"
uv pip install --prerelease=allow "ovos-tool-adapters[utcp]"
```

The settings of `ovos-mcp-toolbox`:

```json
{"transport": "http", "url": "http://localhost:9686/mcp"}
```

The settings of `ovos-utcp-toolbox`:

```json
{
  "utcp_config": {
    "manual_call_templates": [
      {"name": "ovos_translate", "call_template_type": "http",
       "url": "http://localhost:9686/utcp", "http_method": "GET"}
    ]
  }
}
```

The UTCP toolbox replaces each dot in a tool name with `_`.

## MCP tools

The MCP server name is `ovos-translate`.

| Tool | Arguments | Returns |
|------|-----------|---------|
| `translate` | `text`, `target_lang`, `source_lang` (optional) | The translation |
| `detect_language` | `text` | A language code |

With no `source_lang`, the server detects the source with the detection plugin, if one is loaded.

## UTCP tools

The manual has `utcp_version` `1.0.0`. Its `manual_version` is the package version.

| Tool | Arguments | Route | Returns |
|------|-----------|-------|---------|
| `ovos_translate.translate` | `tgt_lang`, `utterance` | `/translate/auto/{tgt_lang}/{utterance}` | The translation |
| `ovos_translate.translate_with_source` | `src_lang`, `tgt_lang`, `utterance` | `/translate/{src_lang}/{tgt_lang}/{utterance}` | The translation |
| `ovos_translate.detect_language` | `utterance` | `/detect/{utterance}` | A language code |
| `ovos_translate.classify_language` | `utterance` | `/classify/{utterance}` | A score for each language |
| `ovos_translate.supported_languages` | none | `/status` | `plugin` and `langs` |

The manual takes its base address from the request for `/utcp`.
Behind a proxy, read [Reverse proxy](custom-container.md#reverse-proxy).

## Serve MCP on another path

```python
from ovos_translate_server import start_translate_server
from ovos_translate_server.mcp_server import mount_mcp

app, engine = start_translate_server("ovos-google-translate-plugin")
mount_mcp(app, engine, path="/agents/mcp")
```

Use `mount_mcp`, not `app.mount`: it also starts the MCP session manager with the app.

## MCP with no HTTP API

```bash
python -m ovos_translate_server.mcp_server \
    --tx-engine ovos-google-translate-plugin \
    --detect-engine ovos-lang-detector-plugin-langdetect
```

This process serves MCP at the root path, so the client address is `http://localhost:9687/`.

| Option | Default | Effect |
|--------|---------|--------|
| `--tx-engine` | required | Translation plugin |
| `--detect-engine` | none | Detection plugin |
| `--host` | `127.0.0.1` | Address to bind |
| `--port` | `9687` | TCP port |

## Troubleshooting

**`/mcp` gives a 404 reply.**
Start the server with `--mcp`.
When the `mcp` extra is missing, the server starts without MCP and logs this warning:

```text
MCP support requested (--mcp) but not available. Install with: pip install 'ovos-translate-server[mcp]'
```

**Who can use the tools?**
The HTTP routes, `/utcp` and `/mcp` have no authentication.
Anybody who can reach the port can use the plugins.

---
[← Prev](language-codes.md) · [Home](index.md) · [Next →](custom-container.md)
