"""Download the project data from the Hugging Face bucket into data.nosynch/.

Usage (from the repo root):
    python download_data.py          # preprocessed files (~455 MB)
    python download_data.py --all    # also the raw recipes.db (~9.6 GB)
    python download_data.py --force  # re-download everything

Safe to run repeatedly: a file is only downloaded if it is missing or has
changed in the bucket since the last download (tracked in .manifest.json).
Uses only the standard library, so it works before any venv is set up.
"""

import argparse
import json
import shutil
import sys
import urllib.request
from pathlib import Path

BUCKET = "thasprinkly/recipies"
API_URL = f"https://huggingface.co/api/buckets/{BUCKET}/tree"
FILE_URL = f"https://huggingface.co/buckets/{BUCKET}/resolve/{{path}}"

RAW_FILES = {"recipes.db"}  # large raw data, only downloaded with --all

DATA_DIR = Path(__file__).resolve().parent / "data.nosynch"
MANIFEST = DATA_DIR / ".manifest.json"


def list_remote_files():
    with urllib.request.urlopen(API_URL) as resp:
        entries = json.load(resp)
    return [e for e in entries if e.get("type") == "file"]


def download(path, size, dest):
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(FILE_URL.format(path=path)) as resp, open(tmp, "wb") as out:
        done = 0
        while chunk := resp.read(1 << 20):
            out.write(chunk)
            done += len(chunk)
            print(f"\r  {path}: {done / 1e6:,.0f} / {size / 1e6:,.0f} MB", end="", flush=True)
    print()
    if tmp.stat().st_size != size:
        tmp.unlink()
        raise RuntimeError(f"{path}: size mismatch, download incomplete")
    shutil.move(tmp, dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--all", action="store_true", help="also download the raw recipes.db (~9.6 GB)")
    parser.add_argument("--force", action="store_true", help="re-download even if up to date")
    args = parser.parse_args()

    DATA_DIR.mkdir(exist_ok=True)
    manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}

    for entry in list_remote_files():
        path, size, version = entry["path"], entry["size"], entry.get("xetHash")
        if path in RAW_FILES and not args.all:
            print(f"skip    {path} ({size / 1e9:.1f} GB, use --all)")
            continue
        dest = DATA_DIR / path
        up_to_date = (
            dest.exists()
            and dest.stat().st_size == size
            and manifest.get(path) in (version, None)  # None: file was placed manually
        )
        if up_to_date and not args.force:
            print(f"ok      {path}")
            manifest[path] = version
            continue
        print(f"get     {path}")
        download(path, size, dest)
        manifest[path] = version
        MANIFEST.write_text(json.dumps(manifest, indent=2))

    MANIFEST.write_text(json.dumps(manifest, indent=2))
    print(f"\nData is in {DATA_DIR}")


if __name__ == "__main__":
    sys.exit(main())
