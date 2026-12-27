# Start AgentFlow Studio (FastAPI backend + Vite React frontend)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

Write-Host "[AGENTFLOW] Starting FastAPI Backend on http://127.0.0.1:8000 ..." -ForegroundColor Cyan
Start-Process -FilePath "$Root\.venv\Scripts\python.exe" -ArgumentList "-m", "uvicorn", "backend.main:app", "--host", "127.0.0.1", "--port", "8000" -WorkingDirectory $Root

Write-Host "[AGENTFLOW] Starting Vite Dev Server on http://127.0.0.1:5173 ..." -ForegroundColor Green
Set-Location "$Root\frontend"
npm run dev
