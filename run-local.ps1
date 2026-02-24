$ErrorActionPreference = "Stop"

Write-Host "Starting backend on http://localhost:8000 ..."
Start-Process -FilePath "py" -ArgumentList "-m uvicorn app.main:app --reload --port 8000" -WorkingDirectory "$PSScriptRoot\backend"

Write-Host "Starting frontend on http://localhost:3000 ..."
Start-Process -FilePath "cmd.exe" -ArgumentList "/c npm run dev" -WorkingDirectory "$PSScriptRoot\frontend"

Write-Host "Both processes started."
