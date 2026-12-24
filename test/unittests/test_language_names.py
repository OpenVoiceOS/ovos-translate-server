# Licensed under the Apache License, Version 2.0
"""The names in the ``languages`` replies of the vendor routes."""
import sys

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from ovos_translate_server.routers.amazon_translate import make_amazon_translate_router
from ovos_translate_server.routers.azure_translator import make_azure_translator_router
from ovos_translate_server.routers.libretranslate import make_libretranslate_router


class Engine:
    langs = ["de", "pt"]


@pytest.fixture
def client():
    app = FastAPI()
    for make_router in (make_amazon_translate_router, make_azure_translator_router,
                        make_libretranslate_router):
        app.include_router(make_router(Engine()))
    return TestClient(app)


def _names(client):
    amazon = client.get("/amazon/translate/languages").json()["Languages"]
    azure = client.get("/azure/languages").json()["translation"]
    libre = client.get("/libretranslate/languages").json()
    return ([(e["LanguageCode"], e["LanguageName"]) for e in amazon],
            [(code, e["name"], e["nativeName"]) for code, e in azure.items()],
            [(e["code"], e["name"]) for e in libre])


def test_the_languages_have_their_names(client):
    assert _names(client) == (
        [("de", "German"), ("pt", "Portuguese")],
        [("de", "German", "Deutsch"), ("pt", "Portuguese", "português")],
        [("de", "German"), ("pt", "Portuguese")])


def test_without_linguatag_the_code_is_the_name(client, monkeypatch):
    monkeypatch.setitem(sys.modules, "linguatag", None)  # the import raises ImportError
    assert _names(client) == (
        [("de", "de"), ("pt", "pt")],
        [("de", "de", "de"), ("pt", "pt", "pt")],
        [("de", "de"), ("pt", "pt")])


def test_an_odd_code_keeps_the_list(client, monkeypatch):
    """A plugin can use codes of its own. One with no name is its own name."""
    monkeypatch.setattr(Engine, "langs", ["por_Latn", "auto", "x-foo", "en--US", "português"])
    names = ["Portuguese", "auto", "x-foo", "en--US", "português"]
    amazon, azure, libre = _names(client)
    assert amazon == libre == list(zip(Engine.langs, names))
    assert azure == [(code, name, "português" if code == "por_Latn" else name)
                     for code, name in zip(Engine.langs, names)]
