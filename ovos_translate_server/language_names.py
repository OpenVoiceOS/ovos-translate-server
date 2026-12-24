# Licensed under the Apache License, Version 2.0
"""Names of languages for the vendor routes."""


def language_name(code: str) -> str:
    """The English name of *code*, or *code* when it has none.

    linguatag is optional (the ``lang-names`` extra).
    """
    try:
        import linguatag
    except ImportError:
        return code
    return linguatag.language_name(code) or code


def native_name(code: str) -> str:
    """The name of *code* in its own language, or *code* when it has none."""
    try:
        import linguatag
    except ImportError:
        return code
    return linguatag.autonym(code) or code
