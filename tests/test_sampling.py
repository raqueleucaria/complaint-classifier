import pandas as pd
import pytest

from complaint_classifier.sample import write_sample
from complaint_classifier.sampling import SAMPLE_COLUMNS, distinct_texts, sample_distinct_texts
from complaint_classifier.text import normalize_text


def make_reviews() -> pd.DataFrame:
    rows = [
        # same normalized text under three review_ids (accent/case/space variants)
        ("r03", "o1", 1, "Não recebi"),
        ("r01", "o2", 2, "nao recebi "),
        ("r02", "o3", 1, "NÃO  RECEBI"),
        # review_id linked to two orders (dedupe must count it once)
        ("r04", "o4", 1, "veio quebrado"),
        ("r04", "o5", 1, "veio quebrado"),
        # out of scope: high score, no comment, blank comment
        ("r05", "o6", 5, "ótimo"),
        ("r06", "o7", 1, None),
        ("r07", "o8", 2, "   "),
    ]
    rows += [(f"u{i:03d}", f"p{i:03d}", i % 3 + 1, f"texto único {i}") for i in range(50)]
    return pd.DataFrame(
        rows, columns=["review_id", "order_id", "review_score", "review_comment_message"]
    )


def test_distinct_texts_representative_and_counts():
    pool = distinct_texts(make_reviews()).set_index("review_id")
    assert pool["text_norm"].is_unique
    assert "r05" not in pool.index and "r06" not in pool.index and "r07" not in pool.index
    # smallest review_id represents the group; n_reviews counts distinct review_ids
    assert pool.loc["r01", "n_reviews"] == 3
    assert "r02" not in pool.index and "r03" not in pool.index
    assert pool.loc["r04", "n_reviews"] == 1


def test_sample_columns_and_empty_labels():
    sample = sample_distinct_texts(make_reviews(), n=20, seed=42)
    assert list(sample.columns) == SAMPLE_COLUMNS
    assert len(sample) == 20
    assert (sample["label"] == "").all()
    assert (sample["support_issue"] == "").all()


def test_sample_is_distinct_and_in_scope():
    sample = sample_distinct_texts(make_reviews(), n=40, seed=1)
    assert sample["text"].map(normalize_text).is_unique
    assert sample["review_id"].is_unique
    assert sample["score"].between(1, 3).all()
    assert sample["text"].map(normalize_text).ne("").all()


def test_sample_is_deterministic_and_order_independent():
    reviews = make_reviews()
    a = sample_distinct_texts(reviews, n=25, seed=42)
    b = sample_distinct_texts(reviews.sample(frac=1, random_state=7), n=25, seed=42)
    pd.testing.assert_frame_equal(a, b)


def test_sample_too_large_raises():
    with pytest.raises(ValueError):
        sample_distinct_texts(make_reviews(), n=10_000)


def test_write_sample_never_overwrites(tmp_path):
    source = tmp_path / "reviews.csv"
    make_reviews().to_csv(source, index=False)
    out = tmp_path / "labels" / "sample.csv"

    write_sample(out, n=10, seed=42, source=source)
    labeled = pd.read_csv(out, keep_default_na=False)
    assert list(labeled.columns) == SAMPLE_COLUMNS

    out.write_text("review_id,label\nx,wrong_item\n", encoding="utf-8")
    with pytest.raises(FileExistsError):
        write_sample(out, n=10, seed=42, source=source)
    assert "wrong_item" in out.read_text(encoding="utf-8")
