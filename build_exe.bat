@echo off
echo Installing dependencies...
pip install -r requirements.txt

echo.
echo Building jarvis.exe ...
pyinstaller --onefile --console jarvis.py

echo.
echo Done. Your exe is in the "dist" folder.
echo IMPORTANT: copy your .env file into the "dist" folder next to jarvis.exe
echo.
pause