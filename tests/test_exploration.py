import pandas as pd

from complaint_classifier.exploration import (
    comments_by_score,
    count_low_score_comments,
    duplicated_review_ids,
    has_comment,
)


def make_reviews() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "review_id": ["a", "b", "c", "d", "a", "e"],
            "order_id": ["o1", "o2", "o3", "o4", "o5", "o6"],
            "review_score": [1, 1, 3, 5, 1, 4],
            "review_comment_message": ["ruim", None, "   ", "ótimo", "ruim", "ok"],
        }
    )


def test_has_comment_ignores_null_and_whitespace():
    assert has_comment(make_reviews()).tolist() == [True, False, False, True, True, True]


def test_comments_by_score_covers_all_scores():
    table = comments_by_score(make_reviews())
    assert table.index.tolist() == [1, 2, 3, 4, 5]
    assert table["total"].tolist() == [3, 0, 1, 1, 1]
    assert table["with_comment"].tolist() == [2, 0, 0, 1, 1]
    assert table.loc[1, "pct_with_comment"] == 66.7
    assert pd.isna(table.loc[2, "pct_with_comment"])


def test_count_low_score_comments():
    assert count_low_score_comments(make_reviews()) == 2
    assert count_low_score_comments(make_reviews(), max_score=5) == 4


def test_duplicated_review_ids():
    dups = duplicated_review_ids(make_reviews())
    assert dups["review_id"].tolist() == ["a", "a"]
    assert dups["order_id"].tolist() == ["o1", "o5"]
