@echo off
REM Quick launcher for Crypto Order Block Bot
REM Double-click this file to run the bot with optimized settings

echo ============================================================
echo CRYPTO ORDER BLOCK BOT - QUICK LAUNCHER
echo ============================================================
echo.
echo This will run the bot with OPTIMIZED settings:
echo   - Stop Loss: 1.5%% (tighter risk control)
echo   - Take Profit: 4.0%%
echo   - Min Confluence: 2 signals
echo.
echo Expected performance (demo data):
echo   - 40 trades, 45%% win rate
echo   - +3.29%% return ($329 profit on $10k)
echo   - Max drawdown: -1.26%%
echo.
echo Press Ctrl+C to cancel, or
pause

cd /d %~dp0

echo.
echo Starting bot...
python orderblock_bot_optimized.py

pause
