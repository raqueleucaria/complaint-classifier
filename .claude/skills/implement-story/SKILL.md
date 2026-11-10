---
name: implement-story
description: Implement a user story in complaint-classifier end to end — plan, wait for approval, code with tests, run pytest and ruff, log decisions, commit. Use when the user gives a story or feature to build.
---

# Implement a story

1. **Understand.** Read the story, `CLAUDE.md`, `docs/PRD.md`, `docs/decisions.md` and the
   code it touches. Ask only if a decision is genuinely the user's to make.
2. **Plan, then stop.** Show a short plan: files to change, tests to add, options with a
   recommendation, risks. Wait for explicit approval before writing code.
3. **Implement** in `src/complaint_classifier/` with tests in `tests/`. Respect the rules in
   `CLAUDE.md`: never fill gold labels, never read `data/labels/test.csv`, dedupe before
   any split, every LLM call through the cache.
4. **Verify.** `python -m uv run pytest` and `python -m uv run ruff check .` /
   `ruff format .` must pass. Report failures with their output; never hide them.
5. **Log decisions.** For every choice the user made between options, add an entry to
   `docs/decisions.md` (unknown rationale → `TODO: ask`).
6. **Commit** code, tests and decision entries together, Conventional Commits, in English.
7. **Report in Portuguese:** what changed, test results, open TODOs and questions.
