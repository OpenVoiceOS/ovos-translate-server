# ovos-translate-server documentation

<!-- agent-hint
covers: the reading order of the documentation
source: ovos_translate_server/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md
-->

One server makes an OpenVoiceOS translation plugin available to clients that speak HTTP.

```mermaid
flowchart LR
    C[HTTP client] -->|native and vendor routes| S[ovos-translate-server]
    A[AI agent] -->|UTCP or MCP| S
    S --> T[translation plugin]
    S -.->|optional| D[detection plugin]
```

To install and start the server, read the [README](../README.md#install).

| Page | What you get there |
|------|--------------------|
| [Configuration](configuration.md) | Command line options, plugin settings, extras, Python use |
| [Native HTTP API](http-api.md) | The routes of the server and its error replies |
| [Language detection](detection.md) | Which routes use the detection plugin |
| [Vendor-compatible routes](api-compatibility.md) | Routes, client setup and limits for each vendor |
| [Language codes](language-codes.md) | What each route does with a language code |
| [AI agents](ai-agents.md) | MCP and UTCP recipes and tools |
| [Containers](custom-container.md) | Docker images, settings files and a reverse proxy |
