"""Sampling of distinct review texts for hand labeling."""

import pandas as pd

from complaint_classifier.dataset import TEXT_COLUMN, dedupe_reviews
from complaint_classifier.exploration import has_comment
from complaint_classifier.text import normalize_text

SAMPLE_COLUMNS = ["review_id", "score", "text", "n_reviews", "label", "support_issue"]


def distinct_texts(reviews: pd.DataFrame, max_score: int = 3) -> pd.DataFrame:
    """One row per normalized text among deduplicated reviews with comment and score <= max_score.

    The representative is the review with the smallest review_id; ``n_reviews`` counts the
    review_ids sharing that normalized text. Sorted by normalized text (input-order independent).
    """
    deduped = dedupe_reviews(reviews)
    pool = deduped[has_comment(deduped) & deduped["review_score"].le(max_score)]
    pool = pool.assign(text_norm=pool[TEXT_COLUMN].map(normalize_text))

    n_reviews = pool.groupby("text_norm")["review_id"].nunique().rename("n_reviews")
    representatives = (
        pool.sort_values("review_id")
        .drop_duplicates("text_norm", keep="first")
        .join(n_reviews, on="text_norm")
        .sort_values("text_norm")
        .reset_index(drop=True)
    )
    return representatives


def sample_distinct_texts(
    reviews: pd.DataFrame, n: int = 300, seed: int = 42, max_score: int = 3
) -> pd.DataFrame:
    """Uniform random sample of ``n`` distinct normalized texts, ready for labeling.

    Columns: review_id, score, text, n_reviews, label (empty), support_issue (empty).
    """
    pool = distinct_texts(reviews, max_score=max_score)
    if n > len(pool):
        raise ValueError(f"requested {n} texts but only {len(pool)} distinct texts exist")

    picked = pool.sample(n=n, random_state=seed).reset_index(drop=True)
    return pd.DataFrame(
        {
            "review_id": picked["review_id"],
            "score": picked["review_score"].astype(int),
            "text": picked[TEXT_COLUMN],
            "n_reviews": picked["n_reviews"].astype(int),
            "label": "",
            "support_issue": "",
        },
        columns=SAMPLE_COLUMNS,
    )
