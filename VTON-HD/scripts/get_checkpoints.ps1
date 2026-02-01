param(
    [switch] $Force
)

$repoRoot = Resolve-Path (Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Definition) "..")
Set-Location $repoRoot

$ckptDir = Join-Path $repoRoot "checkpoints"
$dlDir = Join-Path $repoRoot "_downloads\checkpoints_kaggle"
$extracted = Join-Path $dlDir "extracted"
$miscDir = Join-Path $repoRoot "_downloads\misc"

if (-not (Test-Path $ckptDir)) { New-Item -ItemType Directory -Path $ckptDir -Force | Out-Null }
if (-not (Test-Path $dlDir)) { New-Item -ItemType Directory -Path $dlDir -Force | Out-Null }
if (-not (Test-Path $miscDir)) { New-Item -ItemType Directory -Path $miscDir -Force | Out-Null }

function HasRealCheckpoints {
    $items = Get-ChildItem -Path $ckptDir -Force -ErrorAction SilentlyContinue |
             Where-Object { $_.Name -ne ".gitignore" -and $_.Name -ne "extracted" }
    return ($items -ne $null) -and ($items.Count -gt 0)
}

# If already have checkpoints and not forcing, list and exit
if (HasRealCheckpoints -and -not $Force) {
    Write-Host "checkpoints directory already contains files/folders:"
    Get-ChildItem -Path $ckptDir | Where-Object { $_.Name -ne ".gitignore" } | ForEach-Object { Write-Host "  - " $_.Name }
    exit 0
}

Write-Host "Attempting to download checkpoints via Kaggle API..."
Write-Host "Dataset: zenbot99/viton-hd-dataset"

# Check Kaggle credentials
$kaggleJson = Join-Path $env:USERPROFILE ".kaggle\kaggle.json"
if (-not (Test-Path $kaggleJson)) {
    Write-Host ""
    Write-Host "Kaggle API credentials not found." -ForegroundColor Red
    Write-Host "Required file: $kaggleJson"
    Write-Host ""
    Write-Host "To set up:"
    Write-Host "  1) Go to https://www.kaggle.com -> Account -> Create New API Token"
    Write-Host "  2) Download kaggle.json and place it at: $kaggleJson"
    Write-Host "  3) Re-run this script."
    exit 2
}

# Ensure kaggle package is installed in vitonhd
Write-Host "Ensuring kaggle package is installed in conda env 'vitonhd'..."
& conda run -n vitonhd --no-capture-output python -m pip install -U kaggle 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Failed to install kaggle. Trying again..." -ForegroundColor Yellow
    & conda run -n vitonhd --no-capture-output python -m pip install kaggle 2>&1 | Out-Null
}

# Download dataset via Kaggle API
Write-Host "Downloading dataset via Kaggle API..."
$dlCmd = "python -m kaggle datasets download -d zenbot99/viton-hd-dataset -p `"$dlDir`" --unzip"
& conda run -n vitonhd --no-capture-output $dlCmd 2>&1 | Out-Null

if ($LASTEXITCODE -ne 0) {
    Write-Host "Kaggle download failed." -ForegroundColor Red
    Write-Host "Ensure:"
    Write-Host "  - Kaggle credentials are valid (place kaggle.json in $kaggleJson)"
    Write-Host "  - You have accepted the dataset terms at https://www.kaggle.com/datasets/zenbot99/viton-hd-dataset"
    exit 3
}

Write-Host "Download and unzip complete."

# Find and extract inner checkpoints folder/zip
$innerZip = Get-ChildItem -Path $dlDir -Filter "*checkpoints*.zip" -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1
if ($innerZip) {
    Write-Host "Found inner checkpoints zip:" $innerZip.Name
    Write-Host "Extracting to:" $extracted
    Expand-Archive -LiteralPath $innerZip.FullName -DestinationPath $extracted -Force -ErrorAction SilentlyContinue
}

# Search for a "checkpoints" folder (top-level or in extracted)
$checkpointsFolders = @()
if (Test-Path $extracted) {
    $checkpointsFolders += (Get-ChildItem -Path $extracted -Directory -Filter "checkpoints" -Recurse -ErrorAction SilentlyContinue)
}
$checkpointsFolders += (Get-ChildItem -Path $dlDir -Directory -Filter "checkpoints" -Recurse -ErrorAction SilentlyContinue)
$checkpointsFolders = $checkpointsFolders | Select-Object -Unique

if ($checkpointsFolders.Count -eq 0) {
    Write-Host "Warning: No 'checkpoints' folder found in downloaded content." -ForegroundColor Yellow
    Write-Host "Listing contents of $dlDir :"
    Get-ChildItem -Path $dlDir -Recurse -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "  " $_.FullName }
} else {
    Write-Host "Found inner checkpoints folder(s). Moving contents into $ckptDir ..."
    foreach ($cf in $checkpointsFolders) {
        $items = Get-ChildItem -Path $cf.FullName -Force -ErrorAction SilentlyContinue
        foreach ($it in $items) {
            $dest = Join-Path $ckptDir $it.Name
            if (Test-Path $dest) {
                Write-Host "Skipping existing:" $it.Name
                continue
            }
            try {
                Move-Item -Path $it.FullName -Destination $dest -Force -ErrorAction Stop
                Write-Host "Moved:" $it.Name
            } catch {
                Write-Host "Failed to move $($it.Name), trying copy..." -ForegroundColor Yellow
                try { Copy-Item -Path $it.FullName -Destination $dest -Recurse -Force } catch {}
            }
        }
    }
}

# Clean up mistaken "extracted" folder in checkpoints (if it exists and is not a checkpoint)
$extractedInCkpt = Join-Path $ckptDir "extracted"
if (Test-Path $extractedInCkpt) {
    $hasCheckpointMarkers = (Get-ChildItem -Path $extractedInCkpt -Filter "*.pth" -Recurse -ErrorAction SilentlyContinue).Count -gt 0
    if (-not $hasCheckpointMarkers) {
        Write-Host "Cleaning up mistaken 'extracted' folder from checkpoints..."
        try {
            Move-Item -Path $extractedInCkpt -Destination (Join-Path $miscDir "extracted_old") -Force
            Write-Host "Moved to _downloads\misc\extracted_old"
        } catch {
            Write-Host "Could not move extracted folder; it may be in use or not a real checkpoint folder." -ForegroundColor Yellow
        }
    }
}

# Final verification
Write-Host ""
if (HasRealCheckpoints) {
    Write-Host "Checkpoints successfully placed in:" $ckptDir
    Get-ChildItem -Path $ckptDir | Where-Object { $_.Name -ne ".gitignore" } | ForEach-Object { Write-Host "  - " $_.Name }
    exit 0
} else {
    Write-Host "Checkpoints directory is still empty after download." -ForegroundColor Yellow
    Write-Host "Contents of $dlDir :"
    Get-ChildItem -Path $dlDir -Recurse -ErrorAction SilentlyContinue | Select-Object -First 20 | ForEach-Object { Write-Host "  " $_.Name }
    exit 1
}
