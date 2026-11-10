import math

import pytest

from complaint_classifier.text import normalize_text


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Não recebi", "nao recebi"),  # accents
        ("ÇÃÉÍÓÚÂÊÔÀÜ", "caeiouaeoau"),  # accents + uppercase
        ("PRODUTO Ruim", "produto ruim"),  # uppercase
        ("não   recebi\t\to\nproduto", "nao recebi o produto"),  # internal whitespace
        ("  bom  \n", "bom"),  # leading/trailing whitespace
        ("Péssimo!!! Não volto, nunca...", "pessimo!!! nao volto, nunca..."),  # punctuation kept
    ],
)
def test_normalize_text(raw, expected):
    assert normalize_text(raw) == expected


def test_accented_and_plain_variants_match():
    assert normalize_text("Não recebi o produto") == normalize_text("nao recebi o produto ")


@pytest.mark.parametrize("missing", [None, math.nan, "", "   \n\t"])
def test_missing_or_blank_becomes_empty(missing):
    assert normalize_text(missing) == ""


def test_idempotent():
    once = normalize_text("  Ótimo   PRODUTO! ")
    assert normalize_text(once) == once
