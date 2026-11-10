"""Text normalization shared by splitting, rules and sampling."""

import re
import unicodedata

import pandas as pd

_WHITESPACE = re.compile(r"\s+")


def normalize_text(text: object) -> str:
    """Lowercase, strip accents, collapse internal whitespace and trim the ends.

    Punctuation is kept. Missing values (None/NaN) become an empty string.

    >>> normalize_text("  Não   RECEBI\\no produto! ")
    'nao recebi o produto!'
    """
    if text is None or (not isinstance(text, str) and pd.isna(text)):
        return ""
    decomposed = unicodedata.normalize("NFKD", str(text))
    without_accents = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return _WHITESPACE.sub(" ", without_accents.lower()).strip()
