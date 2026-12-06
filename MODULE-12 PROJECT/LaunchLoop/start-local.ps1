$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendRoot = Join-Path $projectRoot 'backend'
Start-Process -FilePath 'python.exe' -ArgumentList @('-m','uvicorn','app:app','--reload','--host','127.0.0.1','--port','8000') -WorkingDirectory $backendRoot
Start-Process -FilePath 'cmd.exe' -ArgumentList @('/c','npm','run','dev','--','--host=127.0.0.1','--port=5173') -WorkingDirectory $projectRoot
Start-Sleep -Seconds 3
Write-Host 'LaunchLoop started:' -ForegroundColor Green
Write-Host 'Frontend: http://localhost:5173/'
Write-Host 'API docs: http://localhost:8000/docs'
