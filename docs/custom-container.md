# Containers

<!-- agent-hint
covers: the Dockerfile and compose file of the repository, an image with your plugins, a reverse proxy
source: Dockerfile, docker-compose.yml, config/mycroft.conf, ovos_translate_server/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md, ai-agents.md
-->

This page shows how to run the server in a container.

## The files of the repository

`Dockerfile` installs `ovos-translate-server` and `ovos-translate-server-plugin` with no `--pre` flag.
The image therefore gets the stable release of the server.
That release has only the native routes, with no vendor routes, `/utcp` or MCP.

`docker-compose.yml` builds that image and publishes it on port `8080`.
The server in it uses the client plugin, so another translation server does the work.
By default, these are public servers that the client plugin lists.
To use your own server, set `host` in the two plugin sections of `config/mycroft.conf`, under `language`.
The stable release reads the plugin settings only from the `language` section.
The places that [Configuration](configuration.md#plugin-settings) lists apply to the prereleases.

```bash
docker compose up --build
curl http://localhost:8080/status
```

## An image with your plugins

This image installs the prereleases and runs NLLB on your machine.

```dockerfile
FROM python:3.11-slim

RUN pip install --no-cache-dir --pre ovos-translate-server \
    ovos-translate-plugin-nllb ovos-lang-detector-classics-plugin langdetect

ENV XDG_CONFIG_HOME=/config
EXPOSE 9686

ENTRYPOINT ["ovos-translate-server", \
            "--tx-engine", "ovos-translate-plugin-nllb", \
            "--detect-engine", "ovos-lang-detector-plugin-langdetect"]
```

```bash
docker build -t my-translate-server .
docker run -p 9686:9686 \
    -v "$PWD/settings:/config/mycroft" \
    -v nllb-models:/root/.local/share/ctranslate2 \
    my-translate-server
```

The first volume holds your `mycroft.conf`.
Put the plugin settings in the places that [Configuration](configuration.md#plugin-settings) lists.
The second volume keeps the NLLB model between runs.

For MCP, install `"ovos-translate-server[mcp]"` and add `--mcp` to the `ENTRYPOINT`.

## Reverse proxy

The [UTCP manual](ai-agents.md#utcp-tools) builds its addresses from the request that it answers.
A proxy must therefore send the original `Host` header and the `X-Forwarded-Proto` header.

The web server, uvicorn, trusts `X-Forwarded-Proto` only from the addresses in `FORWARDED_ALLOW_IPS`.
By default, these are `127.0.0.1` and `::1`.
When the proxy has another address, set the variable to that address.
Set it to `*` only when nothing except the proxy can reach the server.

```bash
docker run -e FORWARDED_ALLOW_IPS='*' -p 127.0.0.1:9686:9686 my-translate-server
```

Serve the server at the root of a host name.
The command has no option for a path prefix.

The server has no authentication.
Add it in the proxy when the address is public.

---
[← Prev](ai-agents.md) · [Home](index.md)
