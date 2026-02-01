param(
    [switch] $Force
)
$py = "python"
$argList = @()
if ($Force) { $argList += "--force" }
& $py "scripts\kaggle_download_vitonhd.py" $argList
