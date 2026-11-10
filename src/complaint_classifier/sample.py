"""Write the labeling sample to data/labels/sample.csv.

Refuses to overwrite an existing file, so labels already filled in are never lost.

Usage:
    uv run python -m complaint_classifier.sample [--n 300] [--seed 42] [--out PATH]
"""

import argparse
from pathlib import Path

import pandas as pd

from complaint_classifier.paths import LABELS_DIR, REVIEWS_CSV
from complaint_classifier.sampling import sample_distinct_texts

DEFAULT_OUT = LABELS_DIR / "sample.csv"


def write_sample(
    out: Path = DEFAULT_OUT, n: int = 300, seed: int = 42, source: Path = REVIEWS_CSV
) -> pd.DataFrame:
    """Sample ``n`` distinct texts from ``source`` and write them to ``out`` (never overwrites)."""
    if out.exists():
        raise FileExistsError(f"{out} already exists; refusing to overwrite (it may hold labels)")
    sample = sample_distinct_texts(pd.read_csv(source), n=n, seed=seed)
    out.parent.mkdir(parents=True, exist_ok=True)
    sample.to_csv(out, index=False, encoding="utf-8")
    return sample


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--n", type=int, default=300)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    try:
        sample = write_sample(args.out, args.n, args.seed)
    except FileExistsError as exc:
        raise SystemExit(str(exc)) from exc
    print(f"Wrote {len(sample)} texts to {args.out}")
    print(sample["score"].value_counts().sort_index().to_string())


if __name__ == "__main__":
    main()
