$ErrorActionPreference = "Stop"

Write-Host "=== [1/3] Setting up Python virtual environment ===" -ForegroundColor Cyan
if (-not (Test-Path ".venv")) {
    python -m venv .venv
}

.venv\Scripts\Activate.ps1
python -m pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt

Write-Host "=== [2/3] Starting FastAPI target on http://127.0.0.1:8000 ===" -ForegroundColor Cyan
$serverJob = Start-Job -ScriptBlock {
    param($WorkDir)
    Set-Location $WorkDir
    & .\.venv\Scripts\uvicorn.exe app:app --host 0.0.0.0 --port 8000 --log-level warning
} -ArgumentList (Get-Location).Path

try {
    $ready = $false
    for ($i = 0; $i -lt 30; $i++) {
        try {
            $null = Invoke-RestMethod -Uri "http://127.0.0.1:8000/openapi.json" -TimeoutSec 2
            $ready = $true
            break
        } catch {
            Start-Sleep -Milliseconds 500
        }
    }

    if (-not $ready) {
        throw "FastAPI did not become ready in time."
    }

    Write-Host "=== [3/3] API is running ===" -ForegroundColor Green
    Write-Host "Swagger UI : http://127.0.0.1:8000/docs"
    Write-Host "ReDoc      : http://127.0.0.1:8000/redoc"
    Write-Host "OpenAPI    : http://127.0.0.1:8000/openapi.json"
    Write-Host "Press Ctrl+C to stop the server and exit." -ForegroundColor Yellow

    while ($true) {
        Receive-Job -Job $serverJob -ErrorAction SilentlyContinue
        Start-Sleep -Seconds 2
    }
}
finally {
    Write-Host "`nStopping FastAPI server..." -ForegroundColor Cyan
    if ($serverJob) {
        Stop-Job -Job $serverJob -ErrorAction SilentlyContinue
        Remove-Job -Job $serverJob -Force -ErrorAction SilentlyContinue
    }
}