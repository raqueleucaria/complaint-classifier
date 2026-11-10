"""Download the Olist Brazilian E-Commerce dataset from Kaggle into data/raw/.

Accepted credentials (checked by the Kaggle client in this order):
  1. KAGGLE_API_TOKEN environment variable: the token itself (KGAT_...) or a path to a file
  2. ~/.kaggle/access_token or ~/.kaggle/access_token.txt (new KGAT_... token)
  3. legacy ~/.kaggle/kaggle.json or KAGGLE_USERNAME / KAGGLE_KEY

Usage:
    uv run python -m complaint_classifier.download [--dest PATH] [--force]
"""

import argparse
import os
from pathlib import Path

from complaint_classifier.paths import RAW_DIR, REVIEWS_CSV

DATASET = "olistbr/brazilian-ecommerce"

KAGGLE_DIR = Path.home() / ".kaggle"
TOKEN_FILES = [KAGGLE_DIR / "access_token", KAGGLE_DIR / "access_token.txt"]
LEGACY_FILE = KAGGLE_DIR / "kaggle.json"

HELP_NO_CREDENTIALS = f"""No Kaggle credentials found. Create a token at https://www.kaggle.com/settings/api
and use one of:
  - save it to {TOKEN_FILES[0]} (or {TOKEN_FILES[1].name})
  - set the environment variable KAGGLE_API_TOKEN=KGAT_...
  - legacy: {LEGACY_FILE} or KAGGLE_USERNAME / KAGGLE_KEY"""


def credentials_source() -> str | None:
    """Describe where credentials will come from, without reading or exposing their value."""
    if os.environ.get("KAGGLE_API_TOKEN"):
        return "KAGGLE_API_TOKEN environment variable"
    for path in TOKEN_FILES:
        if path.is_file() and path.stat().st_size > 0:
            return str(path)
    if os.environ.get("KAGGLE_USERNAME") and os.environ.get("KAGGLE_KEY"):
        return "KAGGLE_USERNAME / KAGGLE_KEY environment variables"
    if LEGACY_FILE.is_file():
        return str(LEGACY_FILE)
    return None


def download(dest: Path = RAW_DIR, force: bool = False) -> Path:
    """Download and unzip the dataset into ``dest``. Skips if already present."""
    target = dest / REVIEWS_CSV.name
    if target.exists() and not force:
        print(f"Dataset already present at {dest} (use --force to re-download).")
        return dest

    source = credentials_source()
    if source is None:
        raise SystemExit(HELP_NO_CREDENTIALS)
    print(f"Using Kaggle credentials from: {source}")

    # Imported here: importing the kaggle package triggers authentication.
    from kaggle.api.kaggle_api_extended import KaggleApi

    api = KaggleApi()
    api.authenticate()

    dest.mkdir(parents=True, exist_ok=True)
    print(f"Downloading {DATASET} to {dest} ...")
    api.dataset_download_files(DATASET, path=str(dest), unzip=True, quiet=False)

    files = sorted(p.name for p in dest.glob("*.csv"))
    print(f"Done: {len(files)} CSV files.")
    for name in files:
        print(f"  - {name}")
    return dest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dest", type=Path, default=RAW_DIR, help="output directory")
    parser.add_argument("--force", action="store_true", help="re-download even if present")
    args = parser.parse_args()
    download(args.dest, args.force)


if __name__ == "__main__":
    main()
