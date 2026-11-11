# Decision log

One entry per decision, newest last. Each entry: date, Context, Options, Decision,
Why/Trade-off — at most 6 lines. Unknown rationale is marked `TODO: ask`.

### 2026-11-09 — Raw data not versioned; labels and cache versioned
- **Context:** Olist dataset is licensed CC BY-NC-SA 4.0 (~120 MB of CSVs); project will also produce labels and model-response cache.
- **Options:** version all of `data/`; ignore all of `data/`; ignore only `data/raw/`.
- **Decision:** ignore only `data/raw/`; version `data/labels/` and `data/cache/`.
- **Why/Trade-off:** raw files are re-downloadable and not ours to redistribute. The gold set is the main asset and must be auditable; the cache lets anyone (and CI) run evaluation with no API key, no cost and identical results. Trade-off: repo grows, and the gold set contains Olist texts, so the README must credit Olist and cite CC BY-NC-SA 4.0.

### 2026-11-09 — Kaggle token kept outside the project
- **Context:** download needs a Kaggle credential; Kaggle now issues `KGAT_...` tokens instead of `kaggle.json`.
- **Options:** token file inside the repo (ignored); token in `~/.kaggle/` or `KAGGLE_API_TOKEN` env var.
- **Decision:** `~/.kaggle/access_token[.txt]` or `KAGGLE_API_TOKEN`; `access_token*`, `kaggle.json`, `.env` also in `.gitignore` as a safety net.
- **Why/Trade-off:** a secret never lives in the working tree, so it cannot be committed by accident. Trade-off: each machine must be configured separately.

### 2026-11-10 — Dedupe by review_id before any split
- **Context:** 789 `review_id`s appear in 1,603 rows — same text and score, different `order_id`s.
- **Options:** keep all rows; dedupe after splitting; dedupe before splitting.
- **Decision:** `dedupe_reviews` keeps one row per `review_id` (all orders in `order_ids`) and `split_reviews` always calls it first; conflicting duplicates raise.
- **Why/Trade-off:** otherwise the same review lands in train and test and inflates metrics. Trade-off: per-order information is collapsed into a list.

### 2026-11-10 — Hash-based split instead of sklearn train_test_split
- **Context:** need a train/test split with no leakage of the same review/text across sets.
- **Options:** `sklearn.model_selection.train_test_split`; stable hash of a key per row.
- **Decision:** SHA-256 of `seed:key`, mapped to [0, 1), compared with `test_size`.
- **Why/Trade-off:** stable regardless of row order, new reviews do not move old ones, groups never straddle sets, no sklearn dependency. Trade-off: test fraction is approximate (30.3% on full data) and not stratified by score.

### 2026-11-10 — Hash key = normalized text without accents (option b)
- **Context:** among score 1–3 reviews with comment, 869 (6.08%) share their text with another `review_id` (above the 1% threshold); variants like `não recebi o produto` / `nao recebi o produto`.
- **Options:** (a) lowercase + trimmed text; (b) (a) + strip accents + collapse inner whitespace, punctuation kept; (c) keep `review_id` as key.
- **Decision:** (b), implemented as reusable `normalize_text`; reviews without text fall back to `review_id`.
- **Why/Trade-off:** (b) also groups accent/spacing variants that (a) misses; (c) would leak identical texts. Punctuation kept because normalization only finds repeated texts: stripping it is more aggressive and could merge texts with different meaning, and `???` / `!!!` carry signal. Trade-off: generic texts (e.g. `bom`, 78 reviews) all land on one side; `não recebi` and `não recebi.` count as distinct.

### 2026-11-10 — Sealed test set with 30%
- **Context:** `split_reviews` needs a default test size; the test set is used for final evaluation.
- **Options:** 20% / 30% test; sealed vs. reusable test set.
- **Decision:** `test_size=0.3`; labeled sample split into `data/labels/train.csv` / `test.csv`; only `train.csv` is read. `test.csv` is opened once, by `eval/evaluate.py --final`, after rules, prompts and threshold are frozen in a commit, and only with the user's explicit authorization.
- **Why/Trade-off:** with ~300 labels, 30% gives ~90 test examples (~13 per class), the minimum for per-class metrics to say anything; 20% would give ~60. No model is trained, so train only feeds rules and prompt examples and can be smaller. Trade-off: no intermediate feedback from the test set; tuning relies on train only.

### 2026-11-10 — Shipping-cost complaints stay in other_complaint
- **Context:** in the 50-text train sample, 3/50 (6%) complain about shipping cost/options (#6, #30, #33).
- **Options:** dedicated shipping class; keep in `other_complaint`.
- **Decision:** keep in `other_complaint`; promote to its own class if it exceeds 8% in the 300-review labeling sample.
- **Why/Trade-off:** low frequency so far (6%). 8% of 300 is 24 labels, ~7 in test: a practical minimum of examples, not a statistical cut-off. Trade-off: `other_complaint` mixes shipping with unrelated issues until then.

### 2026-11-10 — support_issue is a flag, not a class
- **Context:** customers mention lack of response or pending refund alongside another problem (sample #10, #42, #46: wrong item, missing item, defect).
- **Options:** a `support_issue` class in the single-label taxonomy; a boolean flag independent of the class.
- **Decision:** boolean flag `support_issue`, set alongside the single class.
- **Why/Trade-off:** lack of response and pending refund almost always come with another root cause; as a class it would compete with that cause on almost every row. Trade-off: one more column to label and evaluate (precision/recall for the flag).

### 2026-11-10 — not_as_described requires mention of listing/description/photo/info
- **Context:** "not as expected" texts can mean a mismatch with the listing or plain disappointment with quality.
- **Options:** any disappointment counts as `not_as_described`; only when the text mentions listing, description, photo or information given.
- **Decision:** the latter; disappointment without that mention is `quality_or_damage`.
- **Why/Trade-off:** almost every quality complaint is a frustrated expectation, so without the rule the two classes blur; a mention of the listing can be checked in the text itself. Trade-off: misleading listings the customer does not mention end up in `quality_or_damage`.

### 2026-11-10 — Everything versioned in English
- **Context:** earlier convention was code in English and docs in Portuguese; skill folders were requested as `implementar-historia` / `revisar-pr`.
- **Options:** keep docs and names in Portuguese; everything versioned in English (code, docs, skills, commits), conversation in Portuguese.
- **Decision:** everything versioned in English; skills named `implement-story` and `review-pr`; `docs/exploration.md` and `README.md` to be translated later.
- **Why/Trade-off:** English is the norm in tech repositories and the code is already in English; mixing languages hurts readability. Trade-off: review examples stay in Portuguese because the data is Portuguese; two existing docs are inconsistent until translated.

### 2026-11-10 — Labeling sample drawn from all score 1–3 reviews, not train only
- **Context:** `data/labels/sample.csv` (300 distinct texts) is labeled first and split into `train.csv` / `test.csv` by `split_reviews` afterwards (rule 3).
- **Options:** sample from the train split only; sample from all deduplicated score 1–3 reviews with comment.
- **Decision:** all score 1–3 reviews with comment (13,555 distinct normalized texts).
- **Why/Trade-off:** sampling from train only would leave the later test split empty. Trade-off: 2 texts were already read in the 50-text exploration sample; the hash split keeps both in train.

### 2026-11-10 — n_reviews counts review_ids sharing the normalized text
- **Context:** each sampled row stands for one normalized text that may appear under several reviews (`bom`: 78).
- **Options:** count within score 1–3 reviews with comment; count across all reviews.
- **Decision:** number of distinct `review_id`s with that normalized text among deduplicated score 1–3 reviews with comment.
- **Why/Trade-off:** that is the universe the classifier processes. For now it is informational only; if time allows, also report metrics weighted by real traffic. Not used to prioritize labeling, so the random draw stays unbiased. Trade-off: the same text with score 4–5 is not counted.

### 2026-11-10 — Representative review = smallest review_id
- **Context:** a normalized text shared by several reviews needs one `review_id`, `score` and `text` in the sample.
- **Options:** smallest `review_id`; random member; most frequent score.
- **Decision:** smallest `review_id`; `text` kept verbatim (not normalized).
- **Why/Trade-off:** deterministic and independent of row order. Trade-off: if members disagree on score, `score` shows only the representative's.

### 2026-11-10 — Uniform sample of distinct texts, seed 42
- **Context:** pick 300 of 13,555 distinct texts for labeling.
- **Options:** uniform over distinct texts; stratified by score.
- **Decision:** uniform, `seed=42`. Real distribution: score 1 = 168 (56.0%), 2 = 54 (18.0%), 3 = 78 (26.0%); population 60.8 / 15.0 / 24.2%.
- **Why/Trade-off:** score proportions follow the population. Trade-off: rare classes get few examples; the file is never overwritten once created (labels are protected).
