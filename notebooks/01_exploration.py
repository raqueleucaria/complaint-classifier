# %% [markdown]
# # Exploração inicial das avaliações (Olist)
#
# Quantas avaliações têm comentário escrito, por nota, e verificação de
# `review_id` duplicado. Rode antes: `uv run python -m complaint_classifier.download`.

# %%
from complaint_classifier.exploration import (
    comments_by_score,
    count_low_score_comments,
    duplicated_review_ids,
    has_comment,
    load_reviews,
)
from complaint_classifier.paths import REVIEWS_CSV

reviews = load_reviews(REVIEWS_CSV)
print(f"Total de avaliações: {len(reviews):,}")
print(f"Com comentário escrito: {int(has_comment(reviews).sum()):,}")

# %% [markdown]
# ## Comentários por nota (1 a 5)

# %%
table = comments_by_score(reviews)
print(table.to_string())

# %% [markdown]
# ## Avaliações com comentário e nota de 1 a 3

# %%
low = count_low_score_comments(reviews, max_score=3)
print(f"Com comentário e nota 1-3: {low:,}")

# %% [markdown]
# ## `review_id` duplicado

# %%
dups = duplicated_review_ids(reviews)
n_ids = dups["review_id"].nunique()
print(f"review_id repetidos: {n_ids:,} ids distintos em {len(dups):,} linhas")
if n_ids:
    same_text = dups.groupby("review_id")["review_comment_message"].nunique(dropna=False).eq(1)
    print(f"  - ids cujas linhas têm o mesmo texto: {int(same_text.sum()):,}")
    multi_order = dups.groupby("review_id")["order_id"].nunique().gt(1)
    print(f"  - ids com order_id diferentes: {int(multi_order.sum()):,}")
    pairs_unique = not reviews.duplicated(["review_id", "order_id"]).any()
    print(f"  - par (review_id, order_id) é único: {pairs_unique}")
    print(dups.head(10)[["review_id", "order_id", "review_score"]].to_string())
