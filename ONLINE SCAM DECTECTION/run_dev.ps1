<#
Run this from the project root PowerShell (run as user):

- Starts the Flask backend (uses `python` on PATH)
- Starts a simple static HTTP server (Python's `http.server`) to serve the frontend on port 8000

Usage:
> .\run_dev.ps1

Notes:
- If Python isn't on PATH, edit the `$python` variable below to the full path to your python.exe
- This script starts each server in a new window so you can see logs.
#>

# Adjust if needed
$python = "python"
$frontendPort = 8000

Write-Host "Starting backend using: $python backend\app.py"
Start-Process -FilePath $python -ArgumentList '.\backend\app.py' -WorkingDirectory (Get-Location) -WindowStyle Normal

Start-Sleep -Seconds 1

Write-Host "Starting frontend static server on http://localhost:$frontendPort"
Start-Process -FilePath $python -ArgumentList "-m", "http.server", "$frontendPort" -WorkingDirectory (Get-Location) -WindowStyle Normal

Write-Host "Both processes started. Open http://localhost:$frontendPort/index.html in your browser to use the app."
Write-Host "If backend still shows unreachable, check the backend terminal window for errors and the browser console for CORS/network errors."