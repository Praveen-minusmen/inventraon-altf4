@echo off
echo Starting Supply Chain AI Tools...
echo.

echo Starting Forecast Service (Port 8001)...
start "Forecast Service" cmd /k "cd /d G:\College Projects\try projects\HTF-I01\forecast 4am && python manage.py runserver 8001"

echo Starting Voice Query AI Service (Port 8002)...
start "Voice Query AI Service" cmd /k "cd /d G:\College Projects\try projects\HTF-I01\voicequery-ai && python manage.py runserver 8002"

echo Starting Main Supply Chain Service (Port 8000)...
start "Main Supply Chain Service" cmd /k "cd /d G:\College Projects\try projects\HTF-I01 && python manage.py runserver 8000"

echo.
echo All services are starting...
echo - Main Supply Chain: http://127.0.0.1:8000
echo - Forecast Service: http://127.0.0.1:8001
echo - Voice Query AI: http://127.0.0.1:8002
echo.
echo Press any key to exit...
pause > nul
