$ErrorActionPreference = 'Stop'

$projectRoot = $PSScriptRoot
$appDirectory = Join-Path $projectRoot 'Main_crop_prediction'
$python = Join-Path $projectRoot 'venv\Scripts\python.exe'

if (-not (Test-Path -LiteralPath $python)) {
    Write-Host 'Creating the project virtual environment...'
    py -3 -m venv (Join-Path $projectRoot 'venv')
    if ($LASTEXITCODE -ne 0) { throw 'Could not create the virtual environment. Install Python 3 and try again.' }
}

$python = Join-Path $projectRoot 'venv\Scripts\python.exe'
$checkScript = "import importlib.util; modules = ['flask', 'joblib', 'numpy', 'cv2', 'sklearn', 'xgboost']; print(' '.join(m for m in modules if importlib.util.find_spec(m) is None))"
$missing = & $python -c $checkScript
if ($LASTEXITCODE -ne 0) { throw 'Could not check the Python dependencies.' }

if ($missing) {
    $packages = @($missing -split '\s+' | ForEach-Object {
        switch ($_) {
            'cv2' { 'opencv-python' }
            'sklearn' { 'scikit-learn' }
            default { $_ }
        }
    })
    Write-Host "Installing required packages: $($packages -join ', ')"
    & $python -m pip install @packages
    if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed. Check your internet connection and try again.' }
}

Set-Location $appDirectory
Write-Host ''
Write-Host 'Crop prediction web app is starting. Open this link:' -ForegroundColor Green
Write-Host 'http://127.0.0.1:5000' -ForegroundColor Cyan
Write-Host 'Press Ctrl+C to stop the server.'
& $python main.py
