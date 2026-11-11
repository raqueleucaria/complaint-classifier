# complaint-classifier

Complaint classifier for customer reviews from the
[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).

## Layout

| Folder | Contents |
|---|---|
| `src/complaint_classifier/` | package code (download, exploration, classifier) |
| `notebooks/` | exploration as `.py` scripts with `# %%` cells (open as notebooks in VS Code/PyCharm) |
| `eval/` | classifier quality evaluation (metrics, labeled sets) |
| `tests/` | automated tests (`pytest`) |
| `docs/` | project decisions and findings |
| `data/raw/` | original dataset downloaded from Kaggle — **not versioned** |
| `data/labels/` | hand labels — versioned |
| `data/cache/` | model response cache — versioned |

Convention: everything versioned (code, docs, skills, commit messages) is in English.

## Setup

Requires [uv](https://docs.astral.sh/uv/).

```bash
uv sync
```

### Kaggle credentials

Create a token at *Kaggle → Settings → API → Create New Token*. Kaggle now issues
a token in the `KGAT_...` format (no longer `kaggle.json`). Use **one** of these options:

- save the token to `~/.kaggle/access_token` (or `access_token.txt`) —
  on Windows: `C:\Users\<user>\.kaggle\access_token.txt`;
- or set the `KAGGLE_API_TOKEN` environment variable to the token
  (or to the path of a file containing it).

The legacy format is still accepted: `~/.kaggle/kaggle.json` or the
`KAGGLE_USERNAME` and `KAGGLE_KEY` variables. The script shows where the credential was read from, never its value.

Never version the token (`access_token*`, `kaggle.json` and `.env` are in `.gitignore`).

## Usage

```bash
# download the dataset to data/raw/
uv run python -m complaint_classifier.download

# exploration: comments per score, score 1-3 with comment, duplicated review_id
uv run python notebooks/01_exploration.py

# tests and lint
uv run pytest
uv run ruff check .
```

## Dataset license

The dataset is made available by Olist under the
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) license
(attribution, non-commercial, share-alike).
The original files are not redistributed in this repository; labels and
derived data versioned here follow the same license.
