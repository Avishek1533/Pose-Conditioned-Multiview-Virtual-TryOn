$exp=(Get-ChildItem -Path .\checkpoints | Where-Object { $_.Name -ne ".gitignore" -and $_.Name -ne "extracted" } | Select-Object -First 1).Name; if(-not $exp){ Write-Host "No real checkpoints found. Try: .\scripts\get_checkpoints.ps1 -Force" ; exit 1 }; Write-Host "Running inference with experiment: $exp"; .\scripts\run_test.ps1 -Name "$exp" -GPUId 0param(
    [Parameter(Mandatory=$false)]
    [string] $Name,

    [int] $GPUId = 0,

    [string] $CondaEnv = "vitonhd"
)

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$repoRoot = Resolve-Path (Join-Path $scriptDir "..")
Set-Location $repoRoot

# Normalize datasets
Write-Host "Normalizing datasets..."
& python .\scripts\normalize_datasets.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "normalize_datasets.py failed with exit code $LASTEXITCODE" -ForegroundColor Red
    exit $LASTEXITCODE
}

# If no Name provided, list experiments and exit
if (-not $Name) {
    Write-Host "No Name provided. Listing available experiments in ./checkpoints..."
    python .\scripts\list_experiments.py
    Write-Host ""
    Write-Host "Run the script again with -Name <experiment_name> (use one of the names above)."
    exit 2
}

# Inspect test.py help to detect supported flags
Write-Host "Inspecting test.py --help to detect supported arguments..."
$helpText = & conda run -n $CondaEnv --no-capture-output python .\test.py --help 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "Warning: running 'python .\test.py --help' returned exit code $LASTEXITCODE. Trying without conda run..."
    $helpText = & python .\test.py --help 2>&1
}

$useDataroot = $false
$useGpuIds = $false

if ($helpText -match "--dataroot") { $useDataroot = $true }
if ($helpText -match "--gpu_ids") { $useGpuIds = $true }
if ($helpText -match "--gpu") { $useGpuIds = $true }

# Build command args based on detected flags
$argsList = @(".\test.py", "--name", $Name)
if ($useDataroot) { $argsList += @("--dataroot", ".\datasets") }
elseif ($helpText -match "--dataset_root") { $argsList += @("--dataset_root", ".\datasets") }

if ($useGpuIds) {
    $argsList += @("--gpu_ids", $GPUId.ToString())
} else {
    # try common alternative flags
    if ($helpText -match "--gpu") { $argsList += @("--gpu", $GPUId.ToString()) }
}

$cmd = "conda run -n $CondaEnv --no-capture-output python " + ($argsList -join " ")
Write-Host "COMMAND:" $cmd

# Execute
cmd.exe /c $cmd
$rc = $LASTEXITCODE
if ($rc -ne 0) {
    Write-Host "test.py exited with code $rc" -ForegroundColor Red
    exit $rc
}

# Attempt to locate result directory
$resultsCandidates = @("results", "checkpoints", "output")
foreach ($c in $resultsCandidates) {
    $p = Join-Path $repoRoot $c
    if (Test-Path $p) {
        Write-Host "Possible results directory detected at:" $p
    }
}

Write-Host "Inference finished."
exit 0
