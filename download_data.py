"""Download the project data from the Hugging Face bucket into data.nosynch/.

Usage (from the repo root):
    python download_data.py          # preprocessed files (~455 MB)
    python download_data.py --all    # also the databases recipes.db (raw, ~9.6 GB) and final.db (~3.4 GB)
    python download_data.py --force  # re-download everything

External data (small, always downloaded, checked against fixed SHA-256 sums):
    recipe1msubs/: Recipe1MSubs ingredient substitution pairs (Fatemi et al. 2023, arXiv:2302.07960),
    from Meta's server as linked in github.com/facebookresearch/gismo; licence CC BY-NC 4.0.
    Ground truth for the meat replacements (library/substitutes.py). Not redistributed: data.nosynch/ is git-ignored.
    usda/: USDA FoodData Central, SR Legacy (April 2018 release, CSV zip), from fdc.nal.usda.gov; US government data,
    public domain. Protein, fat and energy per 100 g of ~7,800 foods, read directly from the zip (library/nutrition.py).

Safe to run repeatedly: a file is only downloaded if it is missing or has
changed in the bucket since the last download (tracked in .manifest.json).
Uses only the standard library, so it works before any venv is set up.
"""

import argparse
import hashlib
import json
import shutil
import sys
import urllib.request
from pathlib import Path

BUCKET = "thasprinkly/recipies"
API_URL = f"https://huggingface.co/api/buckets/{BUCKET}/tree"
FILE_URL = f"https://huggingface.co/buckets/{BUCKET}/resolve/{{path}}"

RAW_FILES = {"recipes.db", "final.db"}  # large databases, only downloaded with --all

# external files: local path -> (url, sha256)
GISMO_URL = "https://dl.fbaipublicfiles.com/gismo/{}"
EXTERNAL_FILES = {
    "recipe1msubs/train_comments_subs.pkl": (GISMO_URL.format("train_comments_subs.pkl"),
                                             "b4d58e6c6c6747671e531812393397acf75c02d2a9ce00c2edcc7794bf567c81"),
    "recipe1msubs/val_comments_subs.pkl": (GISMO_URL.format("val_comments_subs.pkl"),
                                           "4d7e96837c051fbec7464346638942cb66b7841cb998dd6abe1382e2f2ddb3dd"),
    "recipe1msubs/test_comments_subs.pkl": (GISMO_URL.format("test_comments_subs.pkl"),
                                            "0758382cae59697958dd2a5e509c15f8d0417ea1a9e079fd75792779f1ce6174"),
    "usda/FoodData_Central_sr_legacy_food_csv_2018-04.zip": (
        "https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_sr_legacy_food_csv_2018-04.zip",
        "b80817294b8850530aaedf2e515c02593b1824f763a0ff356e5c2081643e6fd0"),
}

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


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def download_external(path, url, checksum, force):
    """Download one external file and check it against its fixed SHA-256 sum."""
    dest = DATA_DIR / path
    if dest.exists() and not force and sha256(dest) == checksum:
        print(f"ok      {path}")
        return
    print(f"get     {path}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(url) as resp, open(tmp, "wb") as out:
        shutil.copyfileobj(resp, out)
    if sha256(tmp) != checksum:
        tmp.unlink()
        raise RuntimeError(f"{path}: checksum mismatch, the file at {url} has changed")
    shutil.move(tmp, dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--all", action="store_true", help="also download recipes.db (~9.6 GB) and final.db (~3.4 GB)")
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
    for path, (url, checksum) in EXTERNAL_FILES.items():
        download_external(path, url, checksum, args.force)
    print(f"\nData is in {DATA_DIR}")


if __name__ == "__main__":
    sys.exit(main())
