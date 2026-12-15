# Creator Engine v1.0.0-RC.1 — Windows Localhost Startup Script
param(
    [string]$DataDir = (Join-Path $env:TEMP "creator_engine_local_runtime"),
    [int]$ApiPort = 8000,
    [int]$StudioPort = 3002
)

$ErrorActionPreference = "Stop"
$RepoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
Set-Location $RepoRoot

New-Item -ItemType Directory -Path "$DataDir\uploads","$DataDir\previews","$DataDir\exports","$DataDir\temporary" -Force | Out-Null
$env:PYTHONPATH = "$RepoRoot;$RepoRoot\apps\api"
$env:ALEMBIC_DATABASE_URL = "sqlite:///$($DataDir -replace '\\','/')/creator_engine.db"
$env:DATABASE_URL = "sqlite+aiosqlite:///$($DataDir -replace '\\','/')/creator_engine.db"
if (-not $env:SECRET_KEY) {
    $env:SECRET_KEY = python -c "import secrets; print(secrets.token_hex(64))"
}
$env:MEDIA_STORAGE_ROOT = $DataDir
$env:STORAGE_UPLOADS = "$DataDir\uploads"
$env:STORAGE_PREVIEWS = "$DataDir\previews"
$env:STORAGE_EXPORTS = "$DataDir\exports"
$env:STORAGE_TEMPORARY = "$DataDir\temporary"
$env:ALLOWED_ORIGINS = "http://127.0.0.1:$StudioPort,http://localhost:$StudioPort,http://127.0.0.1:3001,http://localhost:3001"

Write-Host "[1/3] Applying Alembic migrations (0001..0003) on isolated runtime DB..."
python -m alembic -c database/alembic/alembic.ini upgrade head

if (-not (Test-Path "apps\studio\dist\index.html")) {
    Write-Host "[2/3] Building Clean-Room Unified Studio bundle..."
    npm run build:studio
}

Write-Host "[3/3] Starting API (http://127.0.0.1:$ApiPort) and Studio (http://127.0.0.1:$StudioPort)..."
$apiProc = Start-Process -FilePath "python" -ArgumentList "-m","uvicorn","app.main:app","--host","127.0.0.1","--port","$ApiPort" -PassThru
try {
    npm --prefix apps/studio run preview -- --host 127.0.0.1 --port $StudioPort --strictPort
} finally {
    if ($apiProc -and -not $apiProc.HasExited) {
        Stop-Process -Id $apiProc.Id -Force
    }
}
