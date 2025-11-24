Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "VISTA Face Recognition - Web Interface" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"
Write-Host ""
Write-Host "Starting web server..." -ForegroundColor Yellow
Write-Host ""
Write-Host "Open your browser and go to: " -NoNewline -ForegroundColor Green
Write-Host "http://localhost:5000" -ForegroundColor White
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
python app.py
