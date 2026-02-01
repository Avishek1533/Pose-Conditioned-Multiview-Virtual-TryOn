# VTON-HD Windows Quickstart

Complete setup and inference on Windows.

## Prerequisites

- Windows 10/11
- Conda installed (Anaconda or Miniconda)
- ~50 GB free disk space
- Kaggle account

## Step 1: Verify Scripts

```powershell
cd "D:\Mohoshin thesis\VTON-HD"
.\scripts\self_check.ps1
```

Should show all checks passed.

## Step 2: Setup Environment

Choose one:

**GPU (NVIDIA):**
```powershell
cd "D:\Mohoshin thesis\VTON-HD"
.\scripts\setup_env.ps1 -GPU
```

**CPU:**
```powershell
cd "D:\Mohoshin thesis\VTON-HD"
.\scripts\setup_env.ps1 -CPU
```

**Interactive:**
```powershell
cd "D:\Mohoshin thesis\VTON-HD"
.\scripts\setup_env.ps1
```

Takes 3-10 minutes. Creates `vitonhd` conda environment.

## Step 3: Setup Kaggle Credentials

1. Go to https://www.kaggle.com
2. Sign in, go to Account  API
3. Click "Create New API Token" (downloads kaggle.json)
4. Place at: `%USERPROFILE%\.kaggle\kaggle.json`

Verify:
```powershell
Test-Path "$env:USERPROFILE\.kaggle\kaggle.json"
```

Should return `True`.

## Step 4: Download Dataset

```powershell
conda activate vitonhd
cd "D:\Mohoshin thesis\VTON-HD"
python scripts\kaggle_download_vitonhd.py
```

Takes 30-60 minutes. Downloads to `_downloads\vitonhd\`.

Retry if timeout:
```powershell
python scripts\kaggle_download_vitonhd.py --force
```

## Step 5: Download Checkpoints

1. Get from GitHub: https://github.com/Punith2608/VTON-HD
2. Extract to: `D:\Mohoshin thesis\VTON-HD\checkpoints\`

Example structure:
```
checkpoints/
  vitonhd/
    model.pth
    config.yaml
```

## Step 6: Validate Checkpoints

```powershell
python scripts\validate_checkpoints.py
```

Should list available checkpoints.

## Step 7: Run Inference

```powershell
python scripts\run_inference.py --name vitonhd
```

Results saved to `./results/`

Custom output directory:
```powershell
python scripts\run_inference.py --name vitonhd --output-dir "D:\my_results"
```

## Useful Commands

```powershell
# Activate environment
conda activate vitonhd

# Check environment
python scripts\check_env.py

# Deactivate
conda deactivate

# List all conda environments
conda env list

# Check CUDA availability
python -c "import torch; print(torch.cuda.is_available())"
```

## Troubleshooting

**"conda: The term 'conda' is not recognized"**
- Install Anaconda/Miniconda with "Add conda to PATH" checked

**"Kaggle credentials not found"**
- Check: `Test-Path "$env:USERPROFILE\.kaggle\kaggle.json"`
- Should be: `C:\Users\<YourUsername>\.kaggle\kaggle.json`

**"No module named 'torch'"**
- Activate environment: `conda activate vitonhd`

**"test.py not found"**
- Ensure full repo is cloned

**CUDA not available (but have GPU)**
- Install NVIDIA drivers: `nvidia-smi`
- Rerun setup: `.\scripts\setup_env.ps1 -GPU`

**Download timeout**
- Retry: `python scripts\kaggle_download_vitonhd.py --force`

## Directory Structure

```
D:\Mohoshin thesis\VTON-HD\
 scripts/
    setup_env.ps1
    check_env.py
    self_check.ps1
    kaggle_download_vitonhd.py
    prepare_vitonhd_dataset.py
    validate_checkpoints.py
    run_inference.py
    QUICKSTART.md (this file)
 datasets/                  (created by scripts)
 checkpoints/               (download manually)
 results/                   (inference output)
 test.py                    (from repo)
```

## Quick Workflow

```powershell
# 1. Setup
cd "D:\Mohoshin thesis\VTON-HD"
.\scripts\setup_env.ps1 -GPU
conda activate vitonhd

# 2. Download dataset
python scripts\kaggle_download_vitonhd.py

# 3. Validate
python scripts\validate_checkpoints.py

# 4. Run inference
python scripts\run_inference.py --name vitonhd

# 5. Check results
dir .\results
```

## Notes

- All paths use Windows backslashes (`\`)
- Scripts are designed for Windows PowerShell
- Environments variables used: `%USERPROFILE%`
- CPU/GPU modes supported
- Download ~30 GB dataset automatically
- Dataset preparation automatic

---
Last updated: January 31, 2026
