<#
<#
Create and configure the conda environment `vitonhd` with Python 3.8.
This script is PowerShell-friendly and uses `cmd /c` to call conda where necessary.
#>
param(
    [switch]$GPU,
    [switch]$CPU,
    [switch]$Force
)

$ErrorActionPreference = "Continue"

function Write-Success {
    param($msg)
    Write-Host $msg -ForegroundColor Green
}

function Write-Error_Custom {
    param($msg)
    Write-Host "ERROR: $msg" -ForegroundColor Red
}

function Write-Info {
    param($msg)
    Write-Host $msg -ForegroundColor Cyan
}

function Write-Header {
    param($msg)
    Write-Host ""
    Write-Host (("=" * 80))
    Write-Host $msg -ForegroundColor Yellow
    Write-Host (("=" * 80))
}

Write-Header "VTON-HD Conda Environment Setup"

# Check conda - use cmd.exe to invoke conda properly
Write-Info "Checking conda installation..."
try {
    $condaVersion = cmd /c "conda --version 2>&1"
    Write-Success "OK: $condaVersion"
} catch {
    Write-Error_Custom "Conda not found. Install Anaconda/Miniconda first."
    exit 1
}

# Determine GPU/CPU mode
Write-Header "Setup Mode"
$useGPU = $false
if ($GPU) {
    $useGPU = $true
    Write-Success "GPU mode selected"
} elseif ($CPU) {
    $useGPU = $false
    Write-Success "CPU mode selected"
} else {
    Write-Info "Select mode:"
    Write-Info "  1) GPU (CUDA 11.8)"
    Write-Info "  2) CPU"
    $choice = Read-Host "Enter 1 or 2"
    if ($choice -eq "1") { $useGPU = $true }
    Write-Success "Mode: $(if ($useGPU) { 'GPU' } else { 'CPU' })"
}

# Check if environment exists
Write-Header "Checking Environment"
$envExists = (cmd /c "conda env list 2>&1" | Select-String "vitonhd") -ne $null
if ($envExists -and -not $Force) {
    Write-Info "Environment 'vitonhd' already exists."
    $response = Read-Host "Recreate? (y/n)"
    if ($response -ne "y") {
        Write-Success "Using existing environment."
        exit 0
    }
    Write-Info "Removing old environment..."
    cmd /c "conda remove -n vitonhd --all -y 2>&1" | Out-Null
}

# Create environment
Write-Header "Creating Environment"
Write-Info "Creating vitonhd with Python 3.8..."
cmd /c "conda create -n vitonhd python=3.8 -y 2>&1" | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Error_Custom "Failed to create environment"
    exit 1
}
Write-Success "Environment created"

# Install PyTorch via cmd.exe with proper conda initialization
Write-Header "Installing PyTorch"
if ($useGPU) {
    Write-Info "Installing PyTorch with CUDA 11.8..."
    cmd /c "conda run -n vitonhd pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118 -q 2>&1" | Out-Null
} else {
    Write-Info "Installing PyTorch CPU..."
    cmd /c "conda run -n vitonhd pip install torch torchvision torchaudio -q 2>&1" | Out-Null
}
if ($LASTEXITCODE -ne 0) {
    Write-Error_Custom "PyTorch install failed"
    exit 1
}
Write-Success "PyTorch installed"

# Install dependencies
Write-Header "Installing Dependencies"
$packages = @("kaggle", "opencv-python", "torchgeometry", "tqdm", "pillow", "numpy", "scipy", "scikit-image", "pyyaml")
foreach ($pkg in $packages) {
    Write-Info "Installing $pkg..."
    cmd /c "conda run -n vitonhd pip install $pkg -q 2>&1" | Out-Null
    if ($LASTEXITCODE -ne 0) {
        Write-Info "  WARNING: Failed to install $pkg"
    } else {
        Write-Success "  $pkg OK"
    }
}

# Verify
Write-Header "Verifying Installation"
Write-Info "Running environment import checks via scripts/check_env.py"
cmd /c "conda run -n vitonhd python scripts/check_env.py" | ForEach-Object { Write-Info "  $_" }
if ($LASTEXITCODE -ne 0) {
    Write-Error_Custom "Environment import checks reported issues. Inspect output above."
    exit 1
}

# Complete
Write-Header "SETUP COMPLETE"
Write-Success "Environment 'vitonhd' is ready"
Write-Info ""
Write-Info "Next steps:"
Write-Info "  1. Activate: conda activate vitonhd"
Write-Info "  2. Place kaggle.json at: %USERPROFILE%\.kaggle\kaggle.json"
Write-Info "  3. Run: python scripts\kaggle_download_vitonhd.py"
Write-Info "  4. Download checkpoints to: .\checkpoints\"
Write-Info "  5. Run: python scripts\validate_checkpoints.py"
Write-Info "  6. Run: python scripts\run_inference.py --name vitonhd"
Write-Info ""

exit 0
# Install dependencies
