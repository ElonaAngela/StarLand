@echo off
if "%DATABASE_URL%"=="" (echo Definis DATABASE_URL avant de lancer ce fichier. & pause & exit /b 1)
for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd_HHmmss"') do set stamp=%%i
pg_dump "%DATABASE_URL%" -Fc -f "backup_starland_%stamp%.dump"
echo Sauvegarde terminee.
pause
