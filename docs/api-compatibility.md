# Vendor-compatible routes

<!-- agent-hint
covers: the routes, client setup and limits for seven vendor APIs
source: ovos_translate_server/routers/, test/end2end/sdk_patches.py, examples/
generated: no
verify: python3 docs/check_examples.py
see: language-codes.md, detection.md
-->

A program that uses a commercial translation API can send its requests to this server.
Change the base address of the client to the address of the server, with the vendor prefix.
The server accepts any API key or authorization header and does not check it.

## Routes

LibreTranslate and Azure both define `/translate`, `/detect` and `/languages`.
For this reason, each vendor has its own prefix.

| Vendor | Method | Path |
|--------|--------|------|
| DeepL | POST | `/deepl/v2/translate` |
| DeepLX | POST | `/deeplx/translate` |
| LibreTranslate | POST | `/libretranslate/translate` |
| LibreTranslate | POST | `/libretranslate/detect` |
| LibreTranslate | GET | `/libretranslate/languages` |
| Lingva | GET | `/lingva/api/v1/{source}/{target}/{query}` |
| Google | POST | `/google/language/translate/v2` |
| Google | POST | `/google/language/translate/v2/detect` |
| Google | GET | `/google/language/translate/v2/languages` |
| Azure | POST | `/azure/translate` |
| Azure | POST | `/azure/detect` |
| Azure | GET | `/azure/languages` |
| Amazon | POST | `/amazon` |
| Amazon | POST | `/amazon/translate/text` |
| Amazon | GET | `/amazon/translate/languages` |

A POST request that lacks a required field or parameter gets a 422 reply on every vendor route except `POST /amazon`.
On `POST /amazon`, such a request gets a 400 reply.
An error of the translation plugin gives one of the replies that [Native HTTP API](http-api.md#errors) lists.
An error of the detection plugin gives no error reply on the DeepL, Google, Azure and Amazon routes.
The language in the reply is then `UND` on DeepL and `und` on the other three.

## Client scripts

The `examples/` directory has one script for each client.

| Script | Client to install |
|--------|-------------------|
| [deepl_example.py](../examples/deepl_example.py) | `deepl<2` |
| [deeplx_example.py](../examples/deeplx_example.py) | `deeplx-tr`, `marshmallow<4` |
| [libretranslate_example.py](../examples/libretranslate_example.py) | `libretranslatepy` |
| [lingva_example.py](../examples/lingva_example.py) | none |
| [google_example.py](../examples/google_example.py) | `google-cloud-translate` |
| [azure_example.py](../examples/azure_example.py) | `azure-ai-translation-text<2` |
| [amazon_example.py](../examples/amazon_example.py) | `boto3` |
| [native_example.py](../examples/native_example.py) | none |

The server in these examples runs at `http://localhost:9686`.

## DeepL

```python
import deepl

client = deepl.DeepLClient("any-key", server_url="http://localhost:9686/deepl/")
result = client.translate_text("Hello world", target_lang="DE")
print(result.text)
```

Keep the `/` at the end of `server_url`.
Without it, version 1.32.0 and earlier versions of `deepl` drop the `/deepl` prefix.

`text` is a list in the raw request:

```bash
curl -X POST http://localhost:9686/deepl/v2/translate \
    -H 'Content-Type: application/json' \
    -d '{"text": ["Hello world"], "source_lang": "EN", "target_lang": "DE"}'
```

The server has only the translate route of DeepL.
It has no route for the list of languages ([issue #89](https://github.com/OpenVoiceOS/ovos-translate-server/issues/89)).

## DeepLX

The request holds `text`, `source_lang` and `target_lang`.
The reply holds `code` and `data`.
Install `marshmallow<4` with `deeplx-tr`, because its import fails with `marshmallow` 4.

```bash
curl -X POST http://localhost:9686/deeplx/translate \
    -H 'Content-Type: application/json' \
    -d '{"text": "Hello world", "source_lang": "EN", "target_lang": "DE"}'
```

```python
from deeplx_tr import deeplx_client

result = deeplx_client("Hello world", source_lang="en", target_lang="de",
                       url="http://localhost:9686/deeplx/translate")
```

## LibreTranslate

The POST routes accept a JSON body or a form body.
`q` is one string, not a list.

```bash
curl -X POST http://localhost:9686/libretranslate/translate \
    -H 'Content-Type: application/json' \
    -d '{"q": "Hello world", "source": "en", "target": "de"}'
```

```python
from libretranslatepy import LibreTranslateAPI

client = LibreTranslateAPI("http://localhost:9686/libretranslate/")
print(client.translate("Hello world", "en", "de"))
```

## Lingva

The languages and the text are parts of the path.

```bash
curl http://localhost:9686/lingva/api/v1/en/de/hello%20world
```

A text with `/` between other characters gives a 404 reply on this route, percent-encoded or not.

## Google Cloud Translation v2

```python
from google.auth.credentials import AnonymousCredentials
from google.cloud import translate_v2

client = translate_v2.Client(
    credentials=AnonymousCredentials(),
    client_options={"api_endpoint": "http://localhost:9686/google"},
)
print(client.translate("Hello world", target_language="de")["translatedText"])
```

`q` can be a string or a list of strings.
The server ignores the `format` field.

## Azure Translator v3

Use the 1.x versions of `azure-ai-translation-text`.

```python
from azure.ai.translation.text import TextTranslationClient
from azure.core.credentials import AzureKeyCredential

client = TextTranslationClient(endpoint="http://localhost:9686/azure",
                               credential=AzureKeyCredential("any-key"))
result = client.translate(body=["Hello world"], to_language=["de"])
print(result[0].translations[0].text)
```

In a raw request, `to` holds one or more target languages with commas between them.
The reply writes each target code in uppercase.

```bash
curl -X POST 'http://localhost:9686/azure/translate?api-version=3.0&from=en&to=de,fr' \
    -H 'Content-Type: application/json' \
    -d '[{"Text": "Hello world"}]'
```

The server ignores `api-version` and `scope`.

## Amazon Translate

```python
import boto3

client = boto3.client("translate", endpoint_url="http://localhost:9686/amazon",
                      region_name="us-east-1",
                      aws_access_key_id="any", aws_secret_access_key="any")
result = client.translate_text(Text="Hello world",
                               SourceLanguageCode="en", TargetLanguageCode="de")
print(result["TranslatedText"])
```

`boto3` sends each action to `POST /amazon` with an `X-Amz-Target` header.
`ListLanguages` gives the list of languages.
The server handles every other action name as `TranslateText`.

```bash
curl -X POST http://localhost:9686/amazon/translate/text \
    -H 'Content-Type: application/json' \
    -d '{"Text": "Hello world", "SourceLanguageCode": "en", "TargetLanguageCode": "de"}'
```

---
[← Prev](detection.md) · [Home](index.md) · [Next →](language-codes.md)
