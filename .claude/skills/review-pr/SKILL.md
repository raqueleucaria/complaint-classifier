---
name: review-pr
description: Review pending changes in complaint-classifier against the project rules — uncommitted changes, or the last commit when the tree is clean. Read-only; reports findings in Portuguese. Use when the user asks for a review.
---

# Review changes

**Scope.** If `git status --porcelain` is not empty, review the uncommitted changes
(`git diff HEAD` plus untracked files). If the tree is clean, review the last commit
(`git show HEAD`). Do not edit, stage or commit anything.

**Check:**
1. Correctness of the changed code; new or changed behavior has tests.
2. `python -m uv run pytest` and `python -m uv run ruff check .` pass.
3. Gold labels: `label` / `support_issue` values in `data/labels/` were not filled or changed by code or by the agent.
4. Sealed test set: nothing reads `data/labels/test.csv` except `eval/evaluate.py --final`.
5. Any split goes through `split_reviews` (dedupe first); no row-level splits.
6. Every LLM call goes through the cache in `data/cache/`.
7. Choices between options have a `docs/decisions.md` entry in the same change.
8. Nothing from `data/raw/`, `.archify/`, `.env`, `access_token*` or `kaggle.json` is included.
9. Versioned text (code, docs, commit message) is in English; Conventional Commits.

**Report in Portuguese:** scope reviewed, then findings ordered by severity
(blocker / should fix / nit), each with `file:line`, the problem and a suggested fix.
Say explicitly when there are no findings.
