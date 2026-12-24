# OpenVoiceOS Translate Server

<!-- agent-hint
covers: what the server does, install, start, the client plugin, links into docs/
source: ovos_translate_server/__init__.py, ovos_translate_server/__main__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://openvoiceos.org) server offers a translation plugin over HTTP.
It can also load a language detection plugin.
Devices and programs send text to it, and it answers with a translation or a language code.
It also accepts the request formats of other translation APIs, and AI agents can use it over UTCP or MCP.

## Install

The stable release on PyPI, 0.0.2, has only the native routes.
These pages describe the prereleases, so allow them:

```bash
uv pip install --prerelease=allow ovos-translate-server \
    ovos-translate-plugin-nllb ovos-lang-detector-classics-plugin langdetect
```

The server holds no translation model.
The second line installs a translation plugin, a detection plugin and the `langdetect` library that the detector uses.

## Start the server

```bash
ovos-translate-server \
    --tx-engine ovos-translate-plugin-nllb \
    --detect-engine ovos-lang-detector-plugin-langdetect
```

The NLLB plugin downloads its model on the first start.
The server listens on `0.0.0.0`, port `9686`.
It has no authentication, so do not expose the port to a network that you do not trust.

Translate from Portuguese to English, then detect a language:

```bash
curl http://localhost:9686/translate/pt/en/o%20meu%20nome%20%C3%A9%20Casimiro
curl http://localhost:9686/detect/o%20meu%20nome%20%C3%A9%20Casimiro
```

Each answer is plain text.

## Use it from OpenVoiceOS

The client plugin [ovos-translate-server-plugin](https://github.com/OpenVoiceOS/ovos-translate-server-plugin) sends the work of a device to your server.
Install it on the device:

```bash
uv pip install ovos-translate-server-plugin
```

Then set it in the `mycroft.conf` of the device.
Replace `SERVER` with the address of your server.

```json
{
  "language": {
    "translation_module": "ovos-translate-plugin-server",
    "detection_module": "ovos-lang-detector-plugin-server",
    "ovos-translate-plugin-server": {"host": "http://SERVER:9686"},
    "ovos-lang-detector-plugin-server": {"host": "http://SERVER:9686"}
  }
}
```

## Documentation

| Page | What you get there |
|------|--------------------|
| [Configuration](docs/configuration.md) | Command line options, plugin settings, extras, Python use |
| [Native HTTP API](docs/http-api.md) | The routes of the server and its error replies |
| [Language detection](docs/detection.md) | Which routes use the detection plugin |
| [Vendor-compatible routes](docs/api-compatibility.md) | DeepL, DeepLX, LibreTranslate, Lingva, Google, Azure and Amazon clients |
| [Language codes](docs/language-codes.md) | What each route does with a language code |
| [AI agents](docs/ai-agents.md) | MCP and UTCP |
| [Containers](docs/custom-container.md) | Docker images, settings files and a reverse proxy |
| [OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/translate-server/) | The server in the OpenVoiceOS system |

## Credits

[TigreGótico](https://tigregotico.pt) develops this server for [OpenVoiceOS](https://openvoiceos.org).

[![NGI0 Commons Fund](./ngi.png)](https://nlnet.nl/project/OpenVoiceOS)

The [NGI0 Commons Fund](https://nlnet.nl/commonsfund) funded this project.
[NLnet](https://nlnet.nl) established the fund with financial support from the European Commission's [Next Generation Internet](https://ngi.eu) programme.
The fund is under the aegis of [DG Communications Networks, Content and Technology](https://commission.europa.eu/about-european-commission/departments-and-executive-agencies/communications-networks-content-and-technology_en), grant agreement No [101135429](https://cordis.europa.eu/project/id/101135429).

## License

[Apache License 2.0](LICENSE.md)
