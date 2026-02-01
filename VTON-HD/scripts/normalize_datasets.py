#!/usr/bin/env python3
"""
Normalize dataset folder if accidentally nested as datasets/datasets.
Ensures final structure: <repo>/datasets/{train,test}/{image,cloth,cloth-mask} and pair txts at datasets root.
"""
import os
import shutil
from pathlib import Path

repo_root = Path(__file__).resolve().parent.parent
datasets_root = repo_root / "datasets"
nested = datasets_root / "datasets"

def move_contents(src: Path, dst: Path):
    dst.mkdir(parents=True, exist_ok=True)
    for item in sorted(src.iterdir()):
        target = dst / item.name
        if target.exists():
            if item.is_dir() and target.is_dir():
                for sub in item.iterdir():
                    dest_sub = target / sub.name
                    if dest_sub.exists():
                        continue
                    try:
                        shutil.move(str(sub), str(dest_sub))
                    except Exception:
                        try:
                            if sub.is_dir():
                                shutil.copytree(sub, dest_sub)
                            else:
                                shutil.copy2(sub, dest_sub)
                        except Exception:
                            pass
                try:
                    item.rmdir()
                except Exception:
                    pass
            else:
                continue
        else:
            try:
                shutil.move(str(item), str(target))
            except Exception:
                try:
                    if item.is_dir():
                        shutil.copytree(item, target)
                    else:
                        shutil.copy2(item, target)
                except Exception:
                    pass

def count_files(p: Path):
    if not p.exists() or not p.is_dir():
        return 0
    return sum(1 for x in p.iterdir() if x.is_file())

def main():
    print("Repo root:", repo_root)
    if nested.exists() and nested.is_dir():
        print("Detected nested datasets directory:", nested)
        print("Moving contents up to:", datasets_root)
        move_contents(nested, datasets_root)
        try:
            nested.rmdir()
            print("Removed empty nested directory.")
        except Exception:
            print("Nested directory not empty or could not be removed; check manually.")
    else:
        print("No nested datasets detected.")

    train = datasets_root / "train"
    test = datasets_root / "test"
    print()
    print("Summary (counts):")
    print(" train images:", count_files(train / "image"))
    print(" train cloth :", count_files(train / "cloth"))
    print(" train masks :", count_files(train / "cloth-mask"))
    print(" test images :", count_files(test / "image"))
    print(" test cloth  :", count_files(test / "cloth"))
    print(" test masks  :", count_files(test / "cloth-mask"))
    tp = datasets_root / "train_pairs.txt"
    qp = datasets_root / "test_pairs.txt"
    print(" train_pairs.txt exists:", tp.exists())
    print(" test_pairs.txt exists :", qp.exists())

if __name__ == "__main__":
    main()
