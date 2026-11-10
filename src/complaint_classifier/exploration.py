"""Exploratory helpers for the Olist reviews table."""

import pandas as pd

SCORES = [1, 2, 3, 4, 5]


def load_reviews(path) -> pd.DataFrame:
    """Load olist_order_reviews_dataset.csv."""
    return pd.read_csv(path)


def has_comment(reviews: pd.DataFrame) -> pd.Series:
    """True where review_comment_message has non-whitespace text."""
    message = reviews["review_comment_message"].fillna("").astype(str)
    return message.str.strip().ne("")


def comments_by_score(reviews: pd.DataFrame) -> pd.DataFrame:
    """Per score (1-5): total reviews, reviews with comment and % with comment."""
    with_comment = has_comment(reviews)
    table = pd.DataFrame(
        {
            "total": reviews.groupby("review_score").size(),
            "with_comment": with_comment.groupby(reviews["review_score"]).sum(),
        }
    ).reindex(SCORES, fill_value=0)
    table["with_comment"] = table["with_comment"].astype(int)
    table["pct_with_comment"] = (
        table["with_comment"] / table["total"].where(table["total"] > 0) * 100
    ).round(1)
    table.index.name = "review_score"
    return table


def count_low_score_comments(reviews: pd.DataFrame, max_score: int = 3) -> int:
    """Number of reviews with a written comment and score <= max_score."""
    mask = has_comment(reviews) & reviews["review_score"].le(max_score)
    return int(mask.sum())


def duplicated_review_ids(reviews: pd.DataFrame) -> pd.DataFrame:
    """All rows whose review_id appears more than once, sorted by review_id."""
    dup = reviews["review_id"].duplicated(keep=False)
    return reviews[dup].sort_values("review_id")
