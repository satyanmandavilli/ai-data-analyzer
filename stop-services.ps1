# AI Data Analyzer - Stop Services Script (PowerShell)
Write-Host "========================================" -ForegroundColor Cyan
Write-Host " Stopping AI Data Analyzer Services" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Set-Location backend

Write-Host "Stopping Docker containers..." -ForegroundColor Yellow
docker-compose down

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "[✓] Services stopped successfully!" -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host "[✗] Error stopping services" -ForegroundColor Red
}

Set-Location ..
Write-Host ""
Read-Host "Press Enter to exit"


