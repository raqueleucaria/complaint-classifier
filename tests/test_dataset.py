import pandas as pd
import pytest

from complaint_classifier.dataset import dedupe_reviews, split_key, split_reviews
from complaint_classifier.paths import REVIEWS_CSV
from complaint_classifier.text import normalize_text


def make_reviews(n_unique: int = 300) -> pd.DataFrame:
    """Synthetic reviews with the leakage traps found in the real data:

    - the same review_id linked to several orders (same text and score);
    - the same text, written with accent/case/space variants, under different review_ids;
    - reviews without comment.
    """
    rows = []
    for i in range(n_unique):
        rid = f"r{i:04d}"
        if i % 10 == 0:
            text = None
        elif i % 7 == 0:
            text = ["Não recebi o produto", "nao recebi o produto ", "NÃO  RECEBI O PRODUTO"][i % 3]
        elif i % 5 == 0:
            text = "bom"
        else:
            text = f"comentario unico {i}"
        n_orders = 3 if i % 4 == 0 else 1
        for j in range(n_orders):
            rows.append(
                {
                    "review_id": rid,
                    "order_id": f"o{i:04d}_{j}",
                    "review_score": i % 3 + 1,
                    "review_comment_message": text,
                }
            )
    return pd.DataFrame(rows)


def assert_no_leakage(train: pd.DataFrame, test: pd.DataFrame) -> None:
    assert not set(train["review_id"]) & set(test["review_id"])
    assert not set(split_key(train)) & set(split_key(test))


# --- the core guarantee --------------------------------------------------------------


@pytest.mark.parametrize("seed", range(20))
@pytest.mark.parametrize("test_size", [0.1, 0.3, 0.5, 0.9])
def test_same_review_id_never_in_train_and_test(seed, test_size):
    reviews = make_reviews()
    train, test = split_reviews(reviews, test_size=test_size, seed=seed, verbose=False)

    assert not set(train["review_id"]) & set(test["review_id"])
    combined = pd.concat([train["review_id"], test["review_id"]])
    assert combined.is_unique
    assert set(combined) == set(reviews["review_id"])


@pytest.mark.parametrize("seed", range(20))
def test_same_normalized_text_never_in_train_and_test(seed):
    train, test = split_reviews(make_reviews(), seed=seed, verbose=False)
    assert_no_leakage(train, test)
    train_texts = set(train["review_comment_message"].map(normalize_text))
    test_texts = set(test["review_comment_message"].map(normalize_text))
    assert not (train_texts & test_texts) - {""}


def test_fixture_would_leak_with_naive_row_split():
    """Control: without dedup, a row-level split puts the same review_id on both sides."""
    reviews = make_reviews()
    naive_train, naive_test = reviews.iloc[::2], reviews.iloc[1::2]
    assert set(naive_train["review_id"]) & set(naive_test["review_id"])


# --- split behaviour -----------------------------------------------------------------


def test_default_test_size_is_30_percent():
    reviews = pd.DataFrame(
        {
            "review_id": [f"r{i}" for i in range(5000)],
            "order_id": [f"o{i}" for i in range(5000)],
            "review_score": 1,
            "review_comment_message": [f"texto {i}" for i in range(5000)],
        }
    )
    train, test = split_reviews(reviews, verbose=False)
    assert len(train) + len(test) == 5000
    assert 0.27 < len(test) / 5000 < 0.33


def test_reports_final_sizes(capsys):
    train, test = split_reviews(make_reviews(), verbose=True)
    out = capsys.readouterr().out
    assert f"train {len(train):,}" in out
    assert f"test {len(test):,}" in out


def test_split_is_deterministic_and_order_independent():
    reviews = make_reviews()
    train_a, test_a = split_reviews(reviews, seed=7, verbose=False)
    shuffled = reviews.sample(frac=1, random_state=123)
    train_b, test_b = split_reviews(shuffled, seed=7, verbose=False)
    assert set(train_a["review_id"]) == set(train_b["review_id"])
    assert set(test_a["review_id"]) == set(test_b["review_id"])


def test_reviews_without_text_are_spread_by_review_id():
    reviews = pd.DataFrame(
        {
            "review_id": [f"r{i}" for i in range(200)],
            "order_id": [f"o{i}" for i in range(200)],
            "review_score": 5,
            "review_comment_message": None,
        }
    )
    train, test = split_reviews(reviews, verbose=False)
    assert len(train) > 0 and len(test) > 0


@pytest.mark.parametrize("bad", [0, 1, -0.1, 1.5])
def test_invalid_test_size(bad):
    with pytest.raises(ValueError):
        split_reviews(make_reviews(), test_size=bad, verbose=False)


# --- dedupe --------------------------------------------------------------------------


def test_dedupe_keeps_one_row_per_review_id_and_all_orders():
    reviews = make_reviews()
    deduped = dedupe_reviews(reviews)
    assert deduped["review_id"].is_unique
    assert len(deduped) == reviews["review_id"].nunique()
    row = deduped.set_index("review_id").loc["r0004"]
    assert row["order_ids"] == ["o0004_0", "o0004_1", "o0004_2"]
    assert row["order_id"] == "o0004_0"


def test_dedupe_rejects_conflicting_duplicates():
    reviews = pd.DataFrame(
        {
            "review_id": ["a", "a"],
            "order_id": ["o1", "o2"],
            "review_score": [1, 5],
            "review_comment_message": ["ruim", "ruim"],
        }
    )
    with pytest.raises(ValueError, match="conflicting"):
        dedupe_reviews(reviews)


# --- real data (skipped when data/raw/ is absent) ------------------------------------


@pytest.mark.skipif(not REVIEWS_CSV.exists(), reason="dataset not downloaded")
def test_real_data_split_has_no_leakage():
    reviews = pd.read_csv(REVIEWS_CSV)
    train, test = split_reviews(reviews, verbose=False)
    assert len(train) + len(test) == 98_410
    assert_no_leakage(train, test)
