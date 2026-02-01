#!/usr/bin/env python3
"""Quick environment check for VTON-HD."""
import sys
import os
import platform

def check_package(name, import_name=None):
    """Check if package is installed."""
    if import_name is None:
        import_name = name
    try:
        __import__(import_name)
        print(f"  OK: {name}")
        return True
    except ImportError:
        print(f"  MISSING: {name}")
        return False

def main():
    print("Checking VTON-HD environment...")
    print()
    print("System:", platform.system(), platform.release())
    print("Python executable:", sys.executable)
    print("Python version:", sys.version.split()[0])
    print()

    packages = [
        ("torch", "torch"),
        ("torchvision", "torchvision"),
        ("opencv-python (cv2)", "cv2"),
        ("torchgeometry", "torchgeometry"),
        ("numpy", "numpy"),
        ("scipy", "scipy"),
        ("scikit-learn", "sklearn"),
        ("Pillow", "PIL"),
        ("tqdm", "tqdm"),
        ("pyyaml", "yaml"),
        ("kaggle", "kaggle"),
    ]

    print("Checking imports:")
    missing = []
    for name, import_name in packages:
        if not check_package(name, import_name):
            missing.append(name)

    print()
    if missing:
        print(f"Missing packages: {', '.join(missing)}")
        print("Install missing packages (example):")
        print("  pip install " + " ".join([
            m.split()[0] for m in missing
        ]))
        # continue to check torch state even if some pkgs missing
    else:
        print("All packages OK!")

    print()
    print("Checking PyTorch:")
    try:
        import torch
        print(f"  PyTorch version: {torch.__version__}")
        cuda_avail = torch.cuda.is_available()
        print(f"  CUDA available: {cuda_avail}")
        try:
            print(f"  Torch CUDA version: {torch.version.cuda}")
        except Exception:
            pass
        try:
            gc = torch.cuda.device_count()
            print(f"  GPU count: {gc}")
            if cuda_avail and gc > 0:
                try:
                    name = torch.cuda.get_device_name(0)
                    print(f"  CUDA device name: {name}")
                except Exception as e:
                    print("  CUDA device name: unavailable (", e, ")")
        except Exception:
            pass
    except Exception as e:
        print(f"  Error checking PyTorch: {e}")

    print()
    print("Environment check complete!")
    return 0

if __name__ == "__main__":
    sys.exit(main())
