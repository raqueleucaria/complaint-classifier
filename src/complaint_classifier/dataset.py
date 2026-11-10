"""Deduplication and leakage-free train/test split for the reviews table."""

import hashlib

import pandas as pd

from complaint_classifier.text import normalize_text

TEXT_COLUMN = "review_comment_message"
CONSISTENCY_COLUMNS = ["review_score", TEXT_COLUMN]


def dedupe_reviews(reviews: pd.DataFrame) -> pd.DataFrame:
    """Keep one row per review_id, collecting every linked order in ``order_ids``.

    The kept row is the one with the smallest order_id (deterministic).
    Raises ValueError if rows sharing a review_id disagree on score or text.
    """
    groups = reviews.groupby("review_id", sort=False)
    conflicts = groups[CONSISTENCY_COLUMNS].nunique(dropna=False).gt(1).any(axis=1)
    if conflicts.any():
        ids = conflicts[conflicts].index.tolist()
        raise ValueError(
            f"{len(ids)} review_id(s) have conflicting score/text across rows: {ids[:10]}"
        )

    order_ids = groups["order_id"].agg(sorted).rename("order_ids")
    deduped = (
        reviews.sort_values(["review_id", "order_id"])
        .drop_duplicates("review_id", keep="first")
        .join(order_ids, on="review_id")
        .reset_index(drop=True)
    )
    return deduped


def split_key(reviews: pd.DataFrame) -> pd.Series:
    """Grouping key for the split: normalized text, or review_id when there is no text.

    Identical texts share a key, so they always land on the same side.
    """
    text = reviews[TEXT_COLUMN].map(normalize_text)
    return text.where(text.ne(""), "review_id:" + reviews["review_id"].astype(str))


def _hash_fraction(key: str, seed: int) -> float:
    """Stable value in [0, 1) derived from ``seed`` and ``key``."""
    digest = hashlib.sha256(f"{seed}:{key}".encode()).digest()
    return int.from_bytes(digest[:8], "big") / 2**64


def split_reviews(
    reviews: pd.DataFrame,
    test_size: float = 0.3,
    seed: int = 0,
    verbose: bool = True,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Deduplicate by review_id, then split by a stable hash of the normalized text.

    Guarantees that no review_id and no normalized text appear in both sets.
    Returns ``(train, test)``.
    """
    if not 0 < test_size < 1:
        raise ValueError(f"test_size must be in (0, 1), got {test_size}")

    deduped = dedupe_reviews(reviews)
    keys = split_key(deduped)
    is_test = keys.map(lambda k: _hash_fraction(k, seed) < test_size)

    train = deduped[~is_test].reset_index(drop=True)
    test = deduped[is_test].reset_index(drop=True)

    if set(train["review_id"]) & set(test["review_id"]):
        raise RuntimeError("review_id leaked between train and test")
    if set(keys[~is_test]) & set(keys[is_test]):
        raise RuntimeError("normalized text leaked between train and test")

    if verbose:
        total = len(deduped)
        print(
            f"split_reviews: {len(reviews):,} rows -> {total:,} unique reviews | "
            f"train {len(train):,} ({len(train) / total:.1%}) | "
            f"test {len(test):,} ({len(test) / total:.1%})"
        )
    return train, test
