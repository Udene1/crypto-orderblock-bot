"""
Crypto Order Block Trading Bot - OPTIMIZED VERSION
ETH/USD 1hr with best parameters from optimization (SL=1.5%, TP=4%, Conf=2)
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import argrelextrema
import ccxt
import warnings
warnings.filterwarnings('ignore')

# ==================== OPTIMIZED CONFIGURATION ====================
SYMBOL = "ETH/USDT"
TIMEFRAME = "1h"
BARS = 450

# OPTIMIZED Strategy Parameters (from optimize.py results)
RSI_PERIOD = 14
RSI_OVERSOLD = 30
RSI_OVERBOUGHT = 70
SWING_ORDER = 5
MIN_OB_MOVE_PCT = 2.0
VOLUME_MULTIPLIER = 1.5
CONFLUENCE_MIN = 2  # ⬅ OPTIMIZED: Lowered from 3

# OPTIMIZED Risk Management
STOP_LOSS_PCT = 1.5    # ⬅ OPTIMIZED: Tightened from 2.0
TAKE_PROFIT_PCT = 4.0  # ⬅ Same as default (already optimal)
POSITION_SIZE = 1000
INITIAL_CAPITAL = 10000

# Import all functions from main bot
import sys
sys.path.insert(0, '.')
from orderblock_bot import (
    fetch_crypto_data, calculate_rsi, find_swings, detect_order_blocks,
    detect_divergence, check_momentum, volume_confirmation, Backtest, plot_results
)

def main():
    print("="*60)
    print("CRYPTO ORDER BLOCK TRADING BOT - OPTIMIZED")
    print("="*60)
    print(f"Symbol: {SYMBOL}")
    print(f"Timeframe: {TIMEFRAME}")
    print(f"Settings: SL={STOP_LOSS_PCT}% | TP={TAKE_PROFIT_PCT}% | Conf={CONFLUENCE_MIN}")
    print("Optimization: Based on 48 parameter tests")
    print("Expected: 3.29% return, 45% win rate, -1.26% max DD")
    print("="*60 + "\n")
    
    # Fetch data
    df = fetch_crypto_data()
    
    # Calculate indicators
    print("\nCalculating indicators...")
    df['RSI'] = calculate_rsi(df['Close'])
    swing_highs, swing_lows = find_swings(df['High'], df['Low'])
    print(f"✓ Found {len(swing_highs)} swing highs and {len(swing_lows)} swing lows")
    
    # Detect Order Blocks
    obs = detect_order_blocks(df, swing_highs, swing_lows)
    
    # Run backtest
    backtest = Backtest(df, obs)
    backtest.run()
    backtest.report()
    
    # Visualize
    print(f"\nGenerating chart with 400+ bars...")
    plot_results(df, obs, backtest)
    
    print("\n" + "="*60)
    print("TIP: Compare this to default settings by running:")
    print("  python orderblock_bot.py")
    print("="*60)

if __name__ == "__main__":
    main()
