Param()
# Ensure .kaggle exists, run fix_kaggle_json.py in conda env vitonhd if present,
# otherwise print exact manual steps to generate credentials.

$kdir = Join-Path $env:USERPROFILE '.kaggle'
if (-Not (Test-Path $kdir)) { New-Item -ItemType Directory -Path $kdir -Force | Out-Null }

$kfile = Join-Path $kdir 'kaggle.json'
if (Test-Path $kfile) {
    Write-Host "Found existing kaggle.json at: $kfile"
    Write-Host "Running normalization script using the 'vitonhd' environment..."
    # run the python fixer under conda run to avoid activation issues
    conda run -n vitonhd --no-capture-output python "scripts/fix_kaggle_json.py"
    if ($LASTEXITCODE -ne 0) {
        Write-Host "The file appears invalid after normalization. Please re-download the token from Kaggle (see instructions below)."
        Write-Host "Kaggle -> Account -> API -> Create New Token -> place kaggle.json into $kdir"
        exit 1
    }
    Write-Host "Normalized and validated kaggle.json"
    exit 0
} else {
    Write-Host "No kaggle.json found in $kdir"
    Write-Host "Steps to create one:"
    Write-Host "1) Open https://www.kaggle.com/settings/account"
    Write-Host "2) Scroll to the 'API' section and click 'Create New API Token'"
    Write-Host "3) Move the downloaded kaggle.json into: $kdir"
    Write-Host "4) Re-run this script or run: conda run -n vitonhd --no-capture-output python scripts/fix_kaggle_json.py"
    exit 2
}
