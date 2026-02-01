#!/usr/bin/env python3
"""Prepare VITON-HD dataset into correct structure."""
import os
import sys
import argparse
import shutil
from pathlib import Path

def eprint(*args, **kwargs):
    """Print to stderr."""
    print(*args, file=sys.stderr, **kwargs)

class DatasetPreparer:
    """Prepare VITON-HD dataset."""
    
    def __init__(self, src, dst):
        """Initialize with source and destination paths."""
        self.src = Path(src).resolve()
        self.dst = Path(dst).resolve()
        self.datasets_root = self.dst / "datasets"
        
    def find_splits(self):
        """Find train and test directories."""
        splits = {}
        
        # Search for train/test directories
        for item in self.src.rglob("*"):
            if not item.is_dir():
                continue
            
            lower_name = item.name.lower()
            if "train" in lower_name and "test" not in lower_name:
                if "train" not in splits:
                    splits["train"] = item
            elif "test" in lower_name:
                if "test" not in splits:
                    splits["test"] = item
        
        return splits
    
    def find_subdir(self, root, keywords):
        """Find subdirectory matching keywords."""
        for item in root.iterdir():
            if not item.is_dir():
                continue
            #!/usr/bin/env python3
            """Prepare VITON-HD dataset into correct structure."""
            import sys
            import argparse
            import shutil
            from pathlib import Path


            def eprint(*args, **kwargs):
                print(*args, file=sys.stderr, **kwargs)


            class DatasetPreparer:
                def __init__(self, src, dst):
                    self.src = Path(src).resolve()
                    self.dst = Path(dst).resolve()
                    self.datasets_root = self.dst

                def find_splits(self):
                    splits = {}
                    for item in self.src.iterdir():
                        if not item.is_dir():
                            continue
                        name = item.name.lower()
                        if 'train' in name and 'test' not in name:
                            splits['train'] = item
                        elif 'test' in name:
                            splits['test'] = item

                    return splits

                def find_subdir(self, root, keywords):
                    for item in root.iterdir():
                        if not item.is_dir():
                            continue
                        lower = item.name.lower()
                        if any(k in lower for k in keywords):
                            return item
                    return None

                def copy_images(self, src_split, dst_split, split_name):
                    image_dir = self.find_subdir(src_split, ['image', 'images', 'img'])
                    cloth_dir = self.find_subdir(src_split, ['cloth', 'clothes', 'garment'])
                    mask_dir = self.find_subdir(src_split, ['mask', 'masks', 'cloth-mask', 'cloth_mask'])

                    if not all([image_dir, cloth_dir, mask_dir]):
                        eprint(f"ERROR: Missing required directories in {split_name}")
                        return False

                    dst_image = dst_split / 'image'
                    dst_cloth = dst_split / 'cloth'
                    dst_mask = dst_split / 'cloth-mask'
                    for d in (dst_image, dst_cloth, dst_mask):
                        d.mkdir(parents=True, exist_ok=True)

                    # copy files (preserve names)
                    for p in image_dir.iterdir():
                        if p.is_file():
                            shutil.copy2(p, dst_image / p.name)
                    for p in cloth_dir.iterdir():
                        if p.is_file():
                            shutil.copy2(p, dst_cloth / p.name)
                    for p in mask_dir.iterdir():
                        if p.is_file():
                            shutil.copy2(p, dst_mask / p.name)

                    print(f"  {split_name} - images: {len(list(dst_image.iterdir()))}, cloth: {len(list(dst_cloth.iterdir()))}, masks: {len(list(dst_mask.iterdir()))}")
                    return True

                def find_pair_file(self, root, split_hint=None):
                    candidates = list(root.glob('*.txt'))
                    if not candidates:
                        return None
                    if split_hint:
                        for c in candidates:
                            if split_hint in c.name.lower():
                                return c
                    for c in candidates:
                        if 'pair' in c.name.lower():
                            return c
                    return candidates[0]

                def prepare(self):
                    print('Finding splits...')
                    splits = self.find_splits()
                    if 'train' not in splits or 'test' not in splits:
                        eprint('ERROR: Could not find both train and test directories')
                        return False

                    print(f"  Found train: {splits['train']}")
                    print(f"  Found test: {splits['test']}")

                    self.datasets_root.mkdir(parents=True, exist_ok=True)

                    for split_name, src_split in splits.items():
                        dst_split = self.datasets_root / split_name
                        dst_split.mkdir(parents=True, exist_ok=True)
                        if not self.copy_images(src_split, dst_split, split_name):
                            return False

                    print('\nCopying pair files...')
                    for split_name, src_split in splits.items():
                        pair = self.find_pair_file(src_split, split_name)
                        if pair:
                            dst_pair = self.datasets_root / f"{split_name}_pairs.txt"
                            shutil.copy2(pair, dst_pair)
                            print(f"  {dst_pair} - OK")
                            try:
                                with open(dst_pair, 'r', encoding='utf-8', errors='ignore') as f:
                                    for _ in range(3):
                                        line = f.readline().strip()
                                        if line:
                                            print(f"    {line}")
                            except Exception as e:
                                eprint(f"  Could not read pair file: {e}")
                        else:
                            eprint(f"  WARNING: No pair file found for {split_name}")

                    print('\nDataset preparation complete!')
                    print(f"  Location: {self.datasets_root}")
                    return True


            def main():
                parser = argparse.ArgumentParser(description='Prepare VITON-HD dataset into correct structure')
                parser.add_argument('--src', required=True, help='Source extracted dataset path')
                parser.add_argument('--dst', required=True, help='Destination root path (e.g. ./datasets)')
                args = parser.parse_args()

                src = Path(args.src)
                dst = Path(args.dst)
                if not src.exists():
                    eprint(f"ERROR: Source path does not exist: {src}")
                    return 1

                preparer = DatasetPreparer(src, dst)
                return 0 if preparer.prepare() else 1


            if __name__ == '__main__':
                sys.exit(main())
