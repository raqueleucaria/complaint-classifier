# Initial exploration

Script: `notebooks/01_exploration.py` · Source: `data/raw/olist_order_reviews_dataset.csv`
(downloaded 2026-11-09, `olistbr/brazilian-ecommerce`).

"Has a comment" criterion: `review_comment_message` is not null and not empty after stripping whitespace.

## Overview

- Total reviews (rows): **99,224**
- With a written comment: **40,950** (41.3%)

## Comments per score

| Score | Total | With comment | % with comment |
|---|---:|---:|---:|
| 1 | 11,424 | 8,744 | 76.5% |
| 2 | 3,151 | 2,145 | 68.1% |
| 3 | 8,179 | 3,556 | 43.5% |
| 4 | 19,142 | 5,970 | 31.2% |
| 5 | 57,328 | 20,535 | 35.8% |

Low scores are commented much more often: 3 in 4 score-1 reviews have text.

## Score 1 to 3 with comment

**14,445** reviews — the most likely universe of complaints and the natural starting
point for labeling.

## Duplicated `review_id`

- **789** `review_id`s appear more than once, adding up to **1,603** rows.
- In all 789 cases the comment text is the same and the `order_id`s differ.
- The (`review_id`, `order_id`) pair is unique.

Interpretation: the same review was linked to more than one order from the same customer;
these are not corrupted records.

**Implication:** for the classifier, the unit must be the `review_id` (dedupe before
labeling and before the train/test split). Otherwise the same text can land in both
sets and inflate the metrics.

## Identical texts under different `review_id`s (score 1 to 3 with comment)

Measured after deduplicating by `review_id`, with text normalized only by lowercasing
and trimming leading/trailing whitespace.

- 14,445 rows → **14,286** unique `review_id`s → 13,603 distinct texts
- **186** texts appear under more than one `review_id`
- **869** reviews (**6.08%**) share their text with another review
  (683, or 4.78%, counting only the excess copies)

Top 10 most repeated texts (number of `review_id`s):

| Reviews | Text |
|---:|---|
| 78 | `bom` |
| 61 | `não recebi o produto` |
| 28 | `ainda não recebi o produto` |
| 24 | `não recebi` |
| 22 | `ok` |
| 22 | `nao recebi o produto` |
| 20 | `muito bom` |
| 17 | `boa` |
| 17 | `recomendo` |
| 16 | `ainda não recebi` |

**Decision:** since it exceeds 1%, the split uses the normalized text as the hash key, so
identical texts always land on the same side. Normalization (`normalize_text`) also
strips accents and collapses inner whitespace, merging variants such as
`não recebi o produto` / `nao recebi o produto`; punctuation is kept. Reviews without
a comment use the `review_id` as the key.

**Note: a low score does not always mean a complaint.** Texts such as `bom`,
`muito bom`, `boa`, `recomendo` and `ok` are among the most frequent in scores 1 to 3.
The score is a noisy signal: the complaint label must come from the text (hand labeling
or rules), not be derived directly from the score.
