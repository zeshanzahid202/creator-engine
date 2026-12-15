param([switch]$Reset)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$SandboxRoot = Join-Path $env:TEMP "creator_engine_demo_sandbox"

if ($Reset -and (Test-Path $SandboxRoot)) {
    Remove-Item -Recurse -Force $SandboxRoot
    Write-Host "Reset previous sandbox state at $SandboxRoot" -ForegroundColor Yellow
}

New-Item -ItemType Directory -Force -Path $SandboxRoot | Out-Null
$MediaDir = Join-Path $SandboxRoot "media_storage"
New-Item -ItemType Directory -Force -Path $MediaDir | Out-Null

Write-Host "[1/3] Seeding isolated SQLite database & synthetic exports..." -ForegroundColor Cyan
python (Join-Path $RepoRoot "scripts\create_acquisition_demo.py") --out-dir $SandboxRoot | Out-Null

$env:DATABASE_URL = "sqlite+aiosqlite:///" + ((Join-Path $SandboxRoot "creator_engine_demo.db") -replace "\\", "/")
$env:MEDIA_STORAGE_ROOT = $MediaDir
$env:ALLOWED_ORIGINS = "http://127.0.0.1:3015"
$env:SECRET_KEY = "demo-sandbox-ephemeral-signing-key-64bytes-minimum-for-localhost-only"
$env:AUTH_ISSUER = "creator-engine-sandbox"
$env:AUTH_AUDIENCE = "creator-engine-users"
$env:PYTHONPATH = "$RepoRoot;$(Join-Path $RepoRoot 'apps\api')"

Write-Host "[2/3] Starting isolated FastAPI server on http://127.0.0.1:8010..." -ForegroundColor Cyan
$ApiProc = Start-Process -FilePath "python" -ArgumentList "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8010" -WorkingDirectory (Join-Path $RepoRoot "apps\api") -PassThru

Write-Host "[3/3] Starting isolated Studio UI on http://127.0.0.1:3015 (VITE_API_URL=http://127.0.0.1:8010/api/v1)..." -ForegroundColor Cyan
$env:VITE_API_URL = "http://127.0.0.1:8010/api/v1"
Write-Host "Login: demo-buyer@example.com / DemoBuyer!2026" -ForegroundColor Green
Write-Host "Press Ctrl+C to stop both processes when finished." -ForegroundColor Gray

try {
    Set-Location (Join-Path $RepoRoot "apps\studio")
    npx vite --host 127.0.0.1 --port 3015 --strictPort
}
finally {
    if ($ApiProc -and !$ApiProc.HasExited) {
        Stop-Process -Id $ApiProc.Id -Force -ErrorAction SilentlyContinue
    }
}
