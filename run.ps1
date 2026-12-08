Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  DeepGuard -- AI Deepfake & Impersonation Shield (SIH 2026)" -ForegroundColor Cyan
Write-Host "  Starting server and launching browser at http://127.0.0.1:5000..." -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Set-Location -Path $PSScriptRoot
Start-Process "http://127.0.0.1:5000"
python app.py
