#!/usr/bin/env python3
"""
Download VITON-HD dataset from Kaggle and extract it for preparation.
Writes to: ./_downloads/vitonhd/
Extracts to: ./_downloads/vitonhd/extracted/
Then calls prepare_vitonhd_dataset.py to populate ./datasets/

Usage: python scripts/kaggle_download_vitonhd.py [--force]
"""
import os
import sys
import argparse
import shutil
import subprocess
from pathlib import Path


def eprint(*args, **kwargs):
    """Print to stderr."""
    print(*args, file=sys.stderr, **kwargs)

def print_header(title):
    print()
    print("=" * 70)
    print(f"  {title}")
    print("=" * 70)
    print()

def check_kaggle_credentials():
    userprofile = os.environ.get("USERPROFILE")
    if not userprofile:
        eprint("ERROR: USERPROFILE environment variable not set")
        return None
    kaggle_dir = Path(userprofile) / ".kaggle"
    kaggle_path = kaggle_dir / "kaggle.json"
    if kaggle_path.exists():
        print(f"Found Kaggle credentials at: {kaggle_path}")
        return kaggle_path
    common_locations = [
        Path(userprofile) / "Downloads" / "kaggle.json",
        Path(userprofile) / "Desktop" / "kaggle.json",
    ]
    for loc in common_locations:
        if loc.exists():
            print(f"Found kaggle.json at: {loc}")
            kaggle_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(loc, kaggle_path)
            print(f"Copied to: {kaggle_path}")
            return kaggle_path
    eprint(f"Kaggle credentials NOT found")
    eprint()
    eprint("Searched locations:")
    eprint(f"  1. {kaggle_path} (standard)")
    for loc in common_locations:
        eprint(f"  2. {loc}")
    eprint()
    eprint("To setup Kaggle credentials:")
    eprint("  1. Go to https://www.kaggle.com")
    eprint("  2. Sign in, go to Account -> API")
    eprint("  3. Click 'Create New API Token' to download kaggle.json")
    eprint("  4. Save to Downloads, Desktop, or manually place at:")
    eprint(f"     {kaggle_path}")
    eprint()
    return None

def run_fix():
    print("Normalizing Kaggle credentials...")
    r = subprocess.run([sys.executable, "scripts/fix_kaggle_json.py"])
    if r.returncode != 0:
        print("ERROR: fix_kaggle_json.py failed. Aborting.")
        sys.exit(1)

def download_dataset(dataset_slug, download_dir):
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
    except ImportError:
        eprint("ERROR: kaggle package not installed")
        eprint("Run: pip install kaggle")
        return False
    print(f"Dataset: {dataset_slug}")
    print(f"Download to: {download_dir}")
    print("Starting download... (may take 10-30 minutes)")
    print()
    try:
        api = KaggleApi()
        api.authenticate()
        api.dataset_download_files(dataset_slug, path=str(download_dir), unzip=False, quiet=False)
        print()
        print("Download completed!")
        return True
    except Exception as e:
        eprint(f"Download failed: {e}")
        return False

def find_zip_files(directory):
    directory = Path(directory)
    if not directory.exists():
        return []
    zips = list(directory.glob("*.zip"))
    return [str(z) for z in zips]

def extract_zips(zip_files, extract_dir):
    extract_dir = Path(extract_dir)
    extract_dir.mkdir(parents=True, exist_ok=True)
    for zip_file in zip_files:
        print(f"Extracting: {Path(zip_file).name}")
        try:
            shutil.unpack_archive(zip_file, str(extract_dir))
            print("  OK")
        except Exception as e:
            eprint(f"  Failed: {e}")
            return False
    return True

def run_prepare_script(src_dir, dst_dir):
    print_header("Running Dataset Preparation")
    cmd = [sys.executable, "scripts/prepare_vitonhd_dataset.py", "--src", str(src_dir), "--dst", str(dst_dir)]
    print(f"Command: {' '.join(cmd)}")
    print()
    result = subprocess.run(cmd, cwd=Path(__file__).parent.parent)
    if result.returncode != 0:
        eprint(f"Preparation failed with code {result.returncode}")
        return False
    return True


def main():
    parser = argparse.ArgumentParser(description="Download and prepare VITON-HD dataset from Kaggle")
    parser.add_argument("--workdir", default=r"_downloads\vitonhd", help="Working directory for downloads")
    parser.add_argument("--dst", default=r".\datasets", help="Destination for prepared dataset")
    parser.add_argument("--force", action="store_true", help="Force re-download")
    parser.add_argument("--slug", default="marquis03/high-resolution-viton-zalando-dataset", help="Kaggle dataset slug")
    args = parser.parse_args()
    repo_root = Path(__file__).parent.parent.resolve()
    workdir = repo_root / args.workdir
    extracted_dir = workdir / "extracted"
    dst_root = repo_root / args.dst
    print_header("Checking Kaggle Credentials")
    if not check_kaggle_credentials():
        return 1
    print("OK")
    workdir.mkdir(parents=True, exist_ok=True)
    print_header("Checking for Existing Downloads")
    existing_zips = find_zip_files(workdir)
    if existing_zips and not args.force:
        print(f"Found {len(existing_zips)} existing zip file(s):")
        for z in existing_zips:
            size_mb = Path(z).stat().st_size / (1024 * 1024)
            print(f"  - {Path(z).name} ({size_mb:.1f} MB)")
        print()
        print("Using existing files.")
        zip_paths = existing_zips
    else:
        print_header("Downloading Dataset")
        run_fix()
        if not download_dataset(args.slug, str(workdir)):
            return 1
        zip_paths = find_zip_files(workdir)
        if not zip_paths:
            eprint("ERROR: No zip files found after download")
            return 1
    print_header("Extracting Dataset")
    if not extract_zips(zip_paths, str(extracted_dir)):
        return 1
    if not run_prepare_script(extracted_dir, dst_root):
        return 1
    print_header("Complete!")
    print(f"Dataset ready at: {dst_root / 'datasets'}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
