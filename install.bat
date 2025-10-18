@echo off
REM Installation script for Windows
REM Double-click this file or run: install.bat

echo ================================================
echo Crypto Order Block Bot - Installation
echo ================================================

REM Check Python
echo.
echo Checking Python version...
python --version
if errorlevel 1 (
    echo ERROR: Python is not installed!
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

REM Create virtual environment
echo.
echo Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo.
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo.
echo Installing dependencies...
pip install -r requirements.txt

REM Create config
if not exist config.yaml (
    echo.
    echo Creating config.yaml from example...
    copy config.example.yaml config.yaml
    echo OK: Created config.yaml (please customize it!)
)

REM Generate sample data
echo.
echo Generating sample data for demo...
python generate_sample_data.py

REM Run test
echo.
echo Running test backtest...
python orderblock_bot.py

echo.
echo ================================================
echo Installation Complete!
echo ================================================
echo.
echo Next steps:
echo 1. Activate virtual environment:
echo    venv\Scripts\activate
echo.
echo 2. Customize config.yaml with your settings
echo.
echo 3. Run backtest:
echo    python orderblock_bot.py
echo.
echo 4. Optimize parameters:
echo    python intelligent_optimizer.py
echo.
echo 5. Read documentation in docs/
echo.
echo For live trading setup, see docs\LIVE_TRADING.md
echo.
echo Happy trading! (Remember: test thoroughly first!)
echo ================================================

pause
