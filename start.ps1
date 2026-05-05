$root = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "Starting backend..." -ForegroundColor Green

Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd '$root\backend'; uvicorn app.main:app --reload"
)

Write-Host "Starting frontend..." -ForegroundColor Green

Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd '$root\frontend'; npm run dev"
)

Write-Host ""
Write-Host "Application started." -ForegroundColor Cyan
Write-Host "Frontend: http://localhost:5173"
Write-Host "Backend docs: http://127.0.0.1:8000/docs"