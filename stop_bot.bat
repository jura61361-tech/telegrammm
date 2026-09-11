@echo off
chcp 65001 > nul
echo Stopping NSAF Telegram AI Chatbot background processes...
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'python(\.exe)?\s+run\.py' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force; Write-Host 'Stopped PID:' $_.ProcessId }"
echo Done.
pause
