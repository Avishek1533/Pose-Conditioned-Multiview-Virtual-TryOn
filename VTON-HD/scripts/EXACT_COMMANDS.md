# ============================================================================
# VTON-HD Windows Setup - EXACT COMMANDS TO RUN
# ============================================================================
# Copy-paste these commands in order in PowerShell (NOT Command Prompt)
# Run as Administrator is NOT required
# ============================================================================

## PREREQUISITES CHECK
# Run these first to verify your system is ready

# Check conda is installed
conda --version

# Check Python is available
python --version

# Check free disk space (need ~50 GB)
Get-Volume


## ============================================================================
## STEP 1: SETUP CONDA ENVIRONMENT
## ============================================================================
# Time: 3-10 minutes
# Choose ONE of the three options below

# OPTION A: GPU Setup (NVIDIA GPU recommended)
cd "D:\Mohoshin thesis\VTON-HD"
.\scripts\setup_env.ps1 -GPU

# OPTION B: CPU Setup (if no GPU)
cd "D:\Mohoshin thesis\VTON-HD"
.\scripts\setup_env.ps1 -CPU

# OPTION C: Interactive Selection (will ask you)
cd "D:\Mohoshin thesis\VTON-HD"
.\scripts\setup_env.ps1


## ============================================================================
## STEP 2: ACTIVATE ENVIRONMENT
## ============================================================================
# Always run this before using scripts

conda activate vitonhd


## ============================================================================
## STEP 3: SETUP KAGGLE CREDENTIALS [MANUAL]
## ============================================================================
# These steps are NOT automated - must be done manually

# 3.1: Get Kaggle API Token
# Open browser: https://www.kaggle.com
# - Sign in (create account if needed)
# - Click your profile icon (top right)
# - Click "Settings"
# - Scroll to "API" section
# - Click "Create New API Token"
# - This downloads "kaggle.json"

# 3.2: Place kaggle.json in correct location
# First, verify your USERPROFILE location:
echo $env:USERPROFILE

# Create .kaggle directory if it doesn't exist:
mkdir "$env:USERPROFILE\.kaggle" -Force

# Move downloaded kaggle.json to:
# C:\Users\<YourUsername>\.kaggle\kaggle.json
# (or wherever $env:USERPROFILE points)

# 3.3: Verify kaggle.json is in correct place
Test-Path "$env:USERPROFILE\.kaggle\kaggle.json"
# Should return: True

# 3.4: Verify contents (optional)
Get-Content "$env:USERPROFILE\.kaggle\kaggle.json"


## ============================================================================
## STEP 4: DOWNLOAD & PREPARE DATASET
## ============================================================================
# Time: 30-60 minutes (depends on internet speed)
# DO NOT interrupt this process

cd "D:\Mohoshin thesis\VTON-HD"
conda activate vitonhd
python scripts\kaggle_download_vitonhd.py

# If download fails or times out, retry with --force:
python scripts\kaggle_download_vitonhd.py --force

# Expected output should show file counts like:
# Training data:
#   Images:     13678
#   Clothing:   13678
#   Masks:      13678
# 
# Test data:
#   Images:     5400
#   Clothing:   5400
#   Masks:      5400


## ============================================================================
## STEP 5: DOWNLOAD PRETRAINED CHECKPOINTS [MANUAL]
## ============================================================================
# These must be downloaded manually from GitHub repo

# 5.1: Find checkpoint URLs
# Visit: https://github.com/Punith2608/VTON-HD
# Look for:
# - Google Drive links
# - Hugging Face model links
# - Pre-trained weights section
# Download the checkpoint files

# 5.2: Create checkpoints directory
mkdir "D:\Mohoshin thesis\VTON-HD\checkpoints" -Force

# 5.3: Place checkpoints
# Extract downloaded checkpoint(s) to:
# D:\Mohoshin thesis\VTON-HD\checkpoints\
# 
# Should look like:
# .\checkpoints\vitonhd\model.pth
# .\checkpoints\vitonhd\config.yaml
# (or similar structure depending on download)

# 5.4: Verify checkpoints are in place
dir "D:\Mohoshin thesis\VTON-HD\checkpoints" -Recurse


## ============================================================================
## STEP 6: VALIDATE CHECKPOINTS
## ============================================================================
# Verify checkpoints are correctly placed

cd "D:\Mohoshin thesis\VTON-HD"
conda activate vitonhd
python scripts\validate_checkpoints.py

# Expected output:
# Checking checkpoints path: D:\Mohoshin thesis\VTON-HD\checkpoints
# Found entries in checkpoints:
#   - vitonhd : folder
# Suggested --name for test.py (best guess): vitonhd


## ============================================================================
## STEP 7: LIST AVAILABLE CHECKPOINTS
## ============================================================================
# Optional - to see what checkpoints are available

cd "D:\Mohoshin thesis\VTON-HD"
conda activate vitonhd
python scripts\run_inference.py --list

# Output shows all checkpoint folders and files


## ============================================================================
## STEP 8: RUN INFERENCE
## ============================================================================
# Time: 5-30 minutes per batch (depends on GPU/CPU)

cd "D:\Mohoshin thesis\VTON-HD"
conda activate vitonhd

# Option A: Run with default checkpoint
python scripts\run_inference.py --name vitonhd

# Option B: Run with custom output directory
python scripts\run_inference.py `
  --name vitonhd `
  --output-dir "D:\Mohoshin thesis\VTON-HD\results"

# Option C: Run with custom dataset
python scripts\run_inference.py `
  --name vitonhd `
  --test-dir "D:\Mohoshin thesis\VTON-HD\datasets\test" `
  --output-dir "D:\Mohoshin thesis\VTON-HD\results"

# Option D: Skip validation (if you know what you're doing)
python scripts\run_inference.py --name vitonhd --skip-validation


## ============================================================================
## STEP 9: VIEW RESULTS
## ============================================================================
# Check inference outputs

# Open results folder
Start-Process "D:\Mohoshin thesis\VTON-HD\results"

# Or list results
dir "D:\Mohoshin thesis\VTON-HD\results"


## ============================================================================
## USEFUL COMMANDS FOR TROUBLESHOOTING
## ============================================================================

# Check if CUDA/GPU is available
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}'); print(f'CUDA version: {torch.version.cuda}')"

# Check PyTorch version
python -c "import torch; print(f'PyTorch: {torch.__version__}')"

# Check installed packages
pip list

# Verify all imports work
python -c "import torch; import cv2; import torchgeometry; import sklearn; print('All imports OK!')"

# List all conda environments
conda env list

# Activate vitonhd environment
conda activate vitonhd

# Deactivate current environment
conda deactivate

# Check current environment
conda info

# Remove vitonhd environment (if you need to start over)
conda remove -n vitonhd --all -y


## ============================================================================
## TROUBLESHOOTING
## ============================================================================

# Issue: "conda: The term 'conda' is not recognized"
# Solution: Reinstall Anaconda/Miniconda with "Add conda to PATH" checked

# Issue: "Kaggle API credentials not found"
# Solution:
cd %USERPROFILE%
dir .kaggle
# If .kaggle folder doesn't exist, download kaggle.json from kaggle.com and place it there

# Issue: "No module named 'torch'"
# Solution: Make sure vitonhd environment is activated
conda activate vitonhd

# Issue: Script permission denied
# Solution: Allow execution in PowerShell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Issue: CUDA not available but have GPU
# Solution: Verify NVIDIA drivers are installed
nvidia-smi
# If command not found, install NVIDIA GPU drivers

# Issue: Download timeout or incomplete
# Solution: Retry with --force flag
python scripts\kaggle_download_vitonhd.py --force


## ============================================================================
## QUICK COPY-PASTE WORKFLOW
## ============================================================================
# The fastest way to run everything (after prerequisites)

cd "D:\Mohoshin thesis\VTON-HD"
.\scripts\setup_env.ps1 -GPU
conda activate vitonhd
python scripts\kaggle_download_vitonhd.py
python scripts\validate_checkpoints.py
python scripts\run_inference.py --name vitonhd


## ============================================================================
## ENVIRONMENT DETAILS
## ============================================================================

# Conda Environment: vitonhd
# Python Version: 3.8
# PyTorch: Latest (GPU with CUDA 11.8 or CPU-only)
# 
# Workspace: D:\Mohoshin thesis\VTON-HD
#
# Key Directories:
# - Dataset:     D:\Mohoshin thesis\VTON-HD\datasets\
# - Checkpoints: D:\Mohoshin thesis\VTON-HD\checkpoints\
# - Results:     D:\Mohoshin thesis\VTON-HD\results\
# - Downloads:   D:\Mohoshin thesis\VTON-HD\_downloads\
#
# Key Scripts:
# - setup_env.ps1                    - Conda environment setup
# - kaggle_download_vitonhd.py       - Dataset download
# - validate_checkpoints.py          - Checkpoint validation
# - run_inference.py                 - Inference runner
# - QUICKSTART.md                    - Complete guide


## ============================================================================
## NEXT STEPS
## ============================================================================

# After successful inference:
# 1. Check results in ./results/
# 2. Examine inference outputs
# 3. Modify test.py if needed
# 4. Run on different datasets
# 5. Fine-tune models (advanced)


## ============================================================================
# End of Commands
# ============================================================================
# Last Updated: January 31, 2026
# Status: Ready to use
# All commands are Windows PowerShell compatible
