# complaint-classifier

Classifies Olist (Brazilian E-Commerce) review comments into 7 complaint classes plus a
`support_issue` flag. Scope, taxonomy and labeling rules: `docs/PRD.md`.
Decision history: `docs/decisions.md`.

## Commands

uv is not on PATH on this machine: always use `python -m uv`.

```bash
python -m uv sync                                         # install deps
python -m uv run python -m complaint_classifier.download  # dataset -> data/raw/
python -m uv run python -m complaint_classifier.sample    # labeling sample (never overwrites)
python -m uv run pytest                                   # tests
python -m uv run ruff check . && python -m uv run ruff format .
```

## Layout

- `src/complaint_classifier/`: package (`paths`, `download`, `text`, `dataset`, `exploration`, `sampling`, `sample`)
- `tests/`: pytest; `eval/`: evaluation (`eval/evaluate.py`, to be created)
- `notebooks/`: `# %%` scripts; `docs/`: PRD, decisions, findings
- `data/raw/`: Kaggle CSVs, git-ignored (CC BY-NC-SA 4.0)
- `data/labels/`: hand-labelled gold set, versioned
- `data/cache/`: LLM response cache, versioned
- `.archify/`: diagram drafts and receipts, git-ignored

## Conventions

- Everything versioned is in English: code, docs, skills, commit messages.
  Only the conversation with the user is in Portuguese.
- `notebooks/01_exploration.py` (cell titles and printed output) is still in Portuguese; to be translated later.
- Conventional Commits.

## Rules

1. **Plan before coding.** Show a short plan and wait for approval before changing code.
2. **Never label the gold set.** You may create files and columns in `data/labels/`,
   but never fill in or change the values of `label` or `support_issue`.
3. **Never read the sealed test set.** After labeling, `split_reviews` splits the sample
   into `data/labels/train.csv` and `data/labels/test.csv`. Read only `train.csv`.
   `eval/evaluate.py` touches `test.csv` only with the explicit `--final` option, used
   once, after rules, prompts and threshold are frozen in a commit, and only with the
   user's explicit authorization.
4. **Dedupe before any split.** Always split with `split_reviews`; never split by rows.
5. **Every LLM call goes through the cache** in `data/cache/`; no direct API calls.
6. **Log decisions.** Every time the user chooses between options, add an entry to
   `docs/decisions.md` (date, Context, Options, Decision, Why/Trade-off; max 6 lines)
   in the same commit as the change. Never invent the rationale: if the why is
   unknown, write `TODO: ask` and ask the user.
