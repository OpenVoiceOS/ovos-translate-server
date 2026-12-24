# Licensed under the Apache License, Version 2.0
"""Translation and detection with the plugins of one server."""
from typing import Dict, Optional

from ovos_utils.log import LOG


def translate(engine, text: str, target: str, source: Optional[str] = None) -> str:
    """Translate *text*; with no *source*, the detection plugin finds it.

    Some translators detect the source themselves and others reject a missing
    one. The translator gets no source when nothing detected it.
    """
    if not source and engine.detect is not None:
        try:
            source = engine.detect.detect(text)
        except Exception as err:  # detection is best-effort
            LOG.warning(f"source language detection failed: {err}")
    if source:
        return engine.tx.translate(text, target=target, source=source)
    return engine.tx.translate(text, target=target)


def _detector(engine, method: str):
    """The plugin that detects: a translator can, but its base class cannot."""
    if engine.detect is not None:
        return engine.detect
    if hasattr(engine.tx, method):
        return engine.tx
    raise NotImplementedError(
        "This server has no language detection plugin. Start it with --detect-engine.")


def detect(engine, text: str) -> str:
    """The language of *text*."""
    return _detector(engine, "detect").detect(text)


def detect_probs(engine, text: str) -> Dict[str, float]:
    """The confidence for each language of *text*."""
    return _detector(engine, "detect_probs").detect_probs(text)
