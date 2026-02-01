# Quick syntax check for all automation scripts
# Usage: .\scripts\self_check.ps1

Write-Host "Checking script syntax..." -ForegroundColor Cyan
Write-Host ""

$ScriptsDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Split-Path -Parent $ScriptsDir

$AllOK = $true

# Check Python scripts
Write-Host "Checking Python scripts..."
$PythonScripts = @(
    "check_env.py",
    "prepare_vitonhd_dataset.py",
    "kaggle_download_vitonhd.py",
    "validate_checkpoints.py",
    "run_inference.py"
)

foreach ($script in $PythonScripts) {
    $path = Join-Path $ScriptsDir $script
    if (Test-Path $path) {
        try {
            python -m py_compile $path 2>&1 | Out-Null
            if ($LASTEXITCODE -eq 0) {
                Write-Host "  OK: $script" -ForegroundColor Green
            } else {
                Write-Host "  ERROR: $script (compile failed)" -ForegroundColor Red
                $AllOK = $false
            }
        } catch {
            Write-Host "  ERROR: $script ($_)" -ForegroundColor Red
            $AllOK = $false
        }
    } else {
        Write-Host "  MISSING: $script" -ForegroundColor Red
        $AllOK = $false
    }
}

Write-Host ""
Write-Host "Checking PowerShell scripts..."

# Check PowerShell script syntax
$PSScripts = @(
    "setup_env.ps1"
)

foreach ($script in $PSScripts) {
    $path = Join-Path $ScriptsDir $script
    if (Test-Path $path) {
        try {
            $null = [System.Management.Automation.PSParser]::Tokenize((Get-Content $path), [ref]$null)
            Write-Host "  OK: $script" -ForegroundColor Green
        } catch {
            Write-Host "  ERROR: $script ($_)" -ForegroundColor Red
            $AllOK = $false
        }
    } else {
        Write-Host "  MISSING: $script" -ForegroundColor Red
        $AllOK = $false
    }
}

Write-Host ""

# Check essential files
Write-Host "Checking essential files..."
$EssentialFiles = @(
    "QUICKSTART.md"
)

foreach ($file in $EssentialFiles) {
    $path = Join-Path $ScriptsDir $file
    if (Test-Path $path) {
        Write-Host "  OK: $file" -ForegroundColor Green
    } else {
        Write-Host "  MISSING: $file" -ForegroundColor Red
        $AllOK = $false
    }
}

Write-Host ""

if ($AllOK) {
    Write-Host "All checks passed!" -ForegroundColor Green
    exit 0
} else {
    Write-Host "Some checks failed!" -ForegroundColor Red
    exit 1
}
