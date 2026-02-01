#!/usr/bin/env python3
import os
import re
import sys
from pathlib import Path

repo_root = Path(__file__).resolve().parent.parent
ckpt_dir = repo_root / "checkpoints"
readme_files = [repo_root / n for n in ("README.md", "README.rst", "README.txt", "docs/README.md")]

def list_checkpoints():
    if not ckpt_dir.exists():
        return []
    items = list(ckpt_dir.iterdir())
    candidates = []
    for it in items:
        if it.is_dir():
            candidates.append(it.name)
        elif it.is_file() and re.search(r'\.(pth|pt|pkl|tar|ckpt)$', it.name, re.I):
            # normalize file -> name without ext
            name = re.sub(r'\.(pth|pt|pkl|tar|ckpt)$', '', it.name, flags=re.I)
            candidates.append(name)
    return candidates

def extract_links_and_names():
    text = ""
    for rf in readme_files:
        if rf.exists():
            try:
                text = rf.read_text(encoding='utf-8', errors='ignore')
                break
            except Exception:
                pass
    if not text:
        return [], []
    # find Google Drive links and any http(s) urls
    urls = re.findall(r'https?://[^\s\)\]]+', text)
    drive_urls = [u for u in urls if 'drive.google.com' in u or 'drive.googleusercontent.com' in u]
    other_urls = [u for u in urls if u not in drive_urls]
    # find filename hints like *.pth, folder names after 'checkpoints' or 'pretrained'
    names = set()
    for m in re.findall(r'[\w\-/\\]+(?:\.pth|\.pt|\.pkl|\.tar|\.zip|\.ckpt)', text, re.I):
        names.add(m)
    # also capture simple tokens that might be folder names (heuristic)
    for m in re.findall(r'checkpoints[/\\]([A-Za-z0-9_.-]+)', text, re.I):
        names.add(m)
    for m in re.findall(r'pretrained[:\s]+([A-Za-z0-9_.-]+)', text, re.I):
        names.add(m)
    return drive_urls + other_urls, sorted(names)

def print_manual_instructions(urls, names):
    print()
    print(">>> Checkpoints directory is empty.")
    print("Possible links found in README (inspect manually):")
    if urls:
        for u in urls:
            print("  -", u)
    else:
        print("  - No HTTP links detected in README; check README.md manually for download instructions.")
    if names:
        print()
        print("Filename/folder hints found in README:")
        for n in names:
            print("  -", n)
    print()
    print("Manual download (recommended):")
    print("  1) Open the link(s) above in your browser.")
    print("  2) Download the file(s)/folder(s) (use 'Download' -> 'Download as ZIP' if folder).")
    print("  3) Extract/copy the downloaded files/folders into the repository checkpoints folder:")
    print(f"     {ckpt_dir}  (create it if missing)")
    print()
    print("Automated (optional) using gdown (if link is a Google Drive folder/file):")
    print("  - Install gdown if needed:")
    print("      pip install gdown")
    print("  - If link is a Google Drive folder URL (https://drive.google.com/drive/folders/<ID>) you can run:")
    print("      gdown --folder 'https://drive.google.com/drive/folders/<ID>' -O .\\checkpoints")
    print("  - If link is a direct file share (https://drive.google.com/file/d/<FILEID>/view) you can run:")
    print("      gdown 'https://drive.google.com/uc?id=<FILEID>' -O .\\checkpoints")
    print()
    print("After placing checkpoints, run scripts\\list_experiments.py to see detected experiment names.")
    print()

def main():
    print("Checking:", ckpt_dir)
    cands = list_checkpoints()
    if cands:
        print("Detected checkpoints / experiments:")
        for c in cands:
            print("  -", c)
        print()
        print("You can run inference with the first detected experiment like this (PowerShell):")
        print(r"  .\scripts\run_test.ps1 -Name " + f'"{cands[0]}"' + " -GPUId 0")
        return 0
    # empty -> parse README for links/hints
    urls, names = extract_links_and_names()
    print_manual_instructions(urls, names)
    return 1

if __name__ == "__main__":
    rc = main()
    sys.exit(rc)
