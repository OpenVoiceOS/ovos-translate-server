"""The base translator class has no ``detect``: a detector must do that work."""
import pytest
from fastapi.testclient import TestClient
from ovos_plugin_manager.templates.language import LanguageDetector, LanguageTranslator

from ovos_translate_server import TranslateEngineWrapper, create_app

TEXT = "bom dia"


class Translator(LanguageTranslator):
    """Needs a source language, as the NLLB plugin does."""

    available_languages = {"pt", "en"}

    def translate(self, text, target=None, source=None):
        if not source:
            raise ValueError("no source language")
        return f"{source}>{target}: {text}"


class Detector(LanguageDetector):
    available_languages = {"pt", "en"}

    def detect(self, text):
        return "pt"

    def detect_probs(self, text):
        return {"pt": 0.9, "en": 0.1}


class BrokenTranslator(Translator):
    def translate(self, text, target=None, source=None):
        raise KeyError("boom")


def _client(detect=None, tx=Translator):
    engine = TranslateEngineWrapper.__new__(TranslateEngineWrapper)
    engine.tx, engine.detect = tx(), detect
    engine.plugin_name, engine.detect_plugin_name = "tx-plugin", None
    return TestClient(create_app(engine), raise_server_exceptions=False)


AUTO_SOURCE = {
    "libretranslate": ("/libretranslate/translate", {"q": TEXT, "target": "en"},
                       lambda r: r["translatedText"]),
    "deeplx": ("/deeplx/translate",
               {"text": TEXT, "source_lang": "auto", "target_lang": "en"}, lambda r: r["data"]),
    "deepl": ("/deepl/v2/translate", {"text": [TEXT], "target_lang": "EN"},
              lambda r: r["translations"][0]["text"]),
    "amazon": ("/amazon/translate/text",
               {"Text": TEXT, "SourceLanguageCode": "auto", "TargetLanguageCode": "en"},
               lambda r: r["TranslatedText"]),
    "google": ("/google/language/translate/v2", {"q": TEXT, "target": "en"},
               lambda r: r["data"]["translations"][0]["translatedText"]),
    "azure": ("/azure/translate?to=en", [{"Text": TEXT}],
              lambda r: r[0]["translations"][0]["text"]),
}


@pytest.mark.parametrize("path, body, text_of", AUTO_SOURCE.values(), ids=AUTO_SOURCE)
def test_a_vendor_route_gives_the_translator_the_detected_source(path, body, text_of):
    reply = _client(Detector()).post(path, json=body)
    assert reply.status_code == 200, reply.text
    assert text_of(reply.json()) == "pt>en: bom dia"


def test_lingva_gives_the_translator_the_detected_source():
    reply = _client(Detector()).get(f"/lingva/api/v1/auto/en/{TEXT}")
    assert reply.status_code == 200, reply.text
    assert reply.json()["translation"] == "pt>en: bom dia"


@pytest.mark.parametrize("method, path, body", [
    ("GET", f"/detect/{TEXT}", None),
    ("GET", f"/classify/{TEXT}", None),
    ("POST", "/libretranslate/detect", {"q": TEXT}),
])
def test_detection_without_a_detector_is_not_implemented(method, path, body):
    reply = _client().request(method, path, json=body)
    assert reply.status_code == 501
    assert "--detect-engine" in reply.json()["detail"]


def test_an_unknown_fault_is_a_500_in_json():
    reply = _client(tx=BrokenTranslator).get(f"/translate/pt/en/{TEXT}")
    assert reply.status_code == 500
    assert reply.json() == {"error": "KeyError", "detail": "'boom'"}
