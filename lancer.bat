@echo off
cd /d "%~dp0"
echo Atelier CNDCI - lancement du projet (python)
echo.
where python >nul 2>nul || (echo [!] Python 3 est introuvable sur cet ordinateur. & echo     Installez-le : https://www.python.org/downloads/ & echo     puis fermez et rouvrez cette fenetre. & goto fin)
call python "main.py"

:fin
echo.
pause
