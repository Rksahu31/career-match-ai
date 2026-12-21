$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location -LiteralPath $projectRoot

$projectPython = Join-Path $projectRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $projectPython)) {
    throw 'Python environment missing. Run: python -m venv .venv; .\.venv\Scripts\python.exe -m pip install -e ".[documents,ml,agents]"'
}

$ollamaExe = Join-Path $projectRoot '.tools\ollama\ollama.exe'
$ollamaProcess = $null
if (Test-Path -LiteralPath $ollamaExe) {
    $env:OLLAMA_MODELS = Join-Path $projectRoot '.models\ollama'
    $env:OLLAMA_HOST = 'http://127.0.0.1:11435'
    $env:OLLAMA_TIMEOUT = '90'
    $ollamaProcess = Start-Process -FilePath $ollamaExe -ArgumentList 'serve' -WindowStyle Hidden -PassThru
}

try {
    Write-Host 'CareerMatch AI: http://127.0.0.1:8765/'
    & $projectPython -m uvicorn backend.api:app --host 127.0.0.1 --port 8765
} finally {
    if ($ollamaProcess -and -not $ollamaProcess.HasExited) {
        Stop-Process -Id $ollamaProcess.Id -Force
    }
}
