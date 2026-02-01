#!/usr/bin/env python3
"""Run VTON-HD inference."""
import sys
import subprocess
import argparse
from pathlib import Path


def eprint(*args, **kwargs):
    print(*args, file=sys.stderr, **kwargs)


def main():
    parser = argparse.ArgumentParser(description="Run VTON-HD inference")
    parser.add_argument("--name", required=True, help="Checkpoint name")
    parser.add_argument("--test-dir", help="Test dataset directory")
    parser.add_argument("--output-dir", default="results", help="Output directory")
    args = parser.parse_args()

    repo_root = Path(__file__).parent.parent.resolve()

    test_py = repo_root / "test.py"
    if not test_py.exists():
        eprint(f"ERROR: test.py not found at {test_py}")
        eprint("Make sure the full VTON-HD repository is cloned")
        return 1

    checkpoint_dir = repo_root / "checkpoints" / args.name
    if not checkpoint_dir.exists():
        eprint(f"ERROR: Checkpoint not found: {checkpoint_dir}")
        eprint("Run: python scripts/validate_checkpoints.py")
        return 1

    output_dir = repo_root / args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    print()
    print("=" * 70)
    print("  VTON-HD Inference")
    print("=" * 70)
    print()
    print(f"Checkpoint: {args.name}")
    print(f"Output: {output_dir}")
    print()
    print("Starting inference...")
    print()

    cmd = [sys.executable, str(test_py), "--name", args.name]
    if args.test_dir:
        cmd.extend(["--vton-dir", str(args.test_dir)])
    cmd.extend(["--save-dir", str(output_dir)])

    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=str(repo_root))

    if result.returncode == 0:
        print()
        print("=" * 70)
        print("  Inference Complete!")
        print("=" * 70)
        print()
        print(f"Results saved to: {output_dir}")
        print()
        return 0
    else:
        eprint()
        eprint(f"Inference failed with code {result.returncode}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
