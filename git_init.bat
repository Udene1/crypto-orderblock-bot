@echo off
REM Quick Git Setup and Push to GitHub
REM Usage: git_init.bat YOUR_GITHUB_USERNAME

if "%1"=="" (
    echo Usage: git_init.bat YOUR_GITHUB_USERNAME
    echo Example: git_init.bat johndoe
    exit /b 1
)

set USERNAME=%1
set REPO_NAME=crypto-orderblock-bot

echo ================================================
echo GitHub Upload Script
echo ================================================
echo Username: %USERNAME%
echo Repository: %REPO_NAME%
echo.
echo Make sure you've created the repository on GitHub first!
echo https://github.com/new
echo.
pause

REM Initialize git if not already
if not exist ".git" (
    echo.
    echo Initializing git repository...
    git init
)

REM Add all files
echo.
echo Adding files...
git add .

REM Create commit
echo.
echo Creating commit...
git commit -m "Initial commit: Crypto Order Block Trading Bot v1.0.0"

REM Add remote
echo.
echo Adding GitHub remote...
git remote remove origin 2>nul
git remote add origin "https://github.com/%USERNAME%/%REPO_NAME%.git"

REM Rename branch to main
echo.
echo Setting branch to main...
git branch -M main

REM Push to GitHub
echo.
echo Pushing to GitHub...
git push -u origin main

echo.
echo ================================================
echo OK: Successfully uploaded to GitHub!
echo ================================================
echo.
echo Repository URL:
echo https://github.com/%USERNAME%/%REPO_NAME%
echo.
echo View your repo:
echo https://github.com/%USERNAME%/%REPO_NAME%
echo.
echo Next steps:
echo 1. Go to your repository on GitHub
echo 2. Edit README.md and replace YOUR_USERNAME with %USERNAME%
echo 3. Add topics: trading-bot, cryptocurrency, python
echo 4. Create first release: v1.0.0
echo 5. Share your bot!
echo.
echo ================================================

pause
