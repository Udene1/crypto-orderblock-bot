"""
Crypto Order Block Trading Bot - ENHANCED VERSION
Educational bot for ETH/USD 1hr with ICT-style order blocks.

KEY ENHANCEMENT: RSI + Divergence together counts as 3 confluence points (strong signal).
This rewards the powerful combination while still allowing trades with other indicators.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import argrelextrema
import ccxt
import warnings
warnings.filterwarnings('ignore')

# ==================== CONFIGURATION ====================
SYMBOL = "ETH/USDT"
TIMEFRAME = "1h"
BARS = 450  # Fetch extra for indicator warm-up
MIN_PLOT_BARS = 400  # Minimum bars to plot

# Strategy Parameters
RSI_PERIOD = 14
RSI_OVERSOLD = 30
RSI_OVERBOUGHT = 70
SWING_ORDER = 5  # For peak detection
MIN_OB_MOVE_PCT = 2.0  # Minimum % move to confirm OB
VOLUME_MULTIPLIER = 1.5  # Volume confirmation threshold
CONFLUENCE_MIN = 3  # Minimum confluences for signal

# Risk Management - OPTIMIZED BY INTELLIGENT ANALYZER
STOP_LOSS_PCT = 4.0    # Widened from 2.0% to reduce excessive stop-outs
TAKE_PROFIT_PCT = 6.0   # Raised from 4.0% for better reward:risk (1.5:1)
POSITION_SIZE = 1000
INITIAL_CAPITAL = 10000

# ==================== DATA FETCHING ====================
def fetch_crypto_data(symbol=SYMBOL, timeframe=TIMEFRAME, bars=BARS):
    """Fetch historical OHLCV data from Binance via CCXT (with offline fallback)"""
    # Try live data first
    try:
        print(f"Fetching {bars} bars of {symbol} {timeframe} from Binance...")
        exchange = ccxt.binance({
            'enableRateLimit': True,
            'options': {'defaultType': 'spot'},
            'timeout': 10000
        })
        
        ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=bars)
        df = pd.DataFrame(ohlcv, columns=['timestamp', 'Open', 'High', 'Low', 'Close', 'Volume'])
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        df.set_index('timestamp', inplace=True)
        print(f"OK: Fetched {len(df)} bars from {df.index[0]} to {df.index[-1]}")
        return df
    
    except Exception as e:
        print(f"WARNING: Network error: {str(e)[:100]}")
        print("Loading cached sample data (demo mode)...")
        
        # Check if sample data exists
        import os
        sample_file = 'sample_eth_data.csv'
        if not os.path.exists(sample_file):
            print("ERROR: No sample data found. Run: python generate_sample_data.py")
            raise
        
        df = pd.read_csv(sample_file, index_col=0, parse_dates=True)
        print(f"OK: Loaded {len(df)} bars from cache (demo data)")
        print(f"   Date range: {df.index[0]} to {df.index[-1]}")
        print(f"   Price range: ${df['Close'].min():.2f} - ${df['Close'].max():.2f}")
        return df

# ==================== INDICATORS ====================
def calculate_rsi(prices, period=RSI_PERIOD):
    """Calculate RSI indicator"""
    delta = prices.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

def find_swings(highs, lows, order=SWING_ORDER):
    """Detect swing highs and lows using local extrema"""
    swing_highs = argrelextrema(highs.values, np.greater, order=order)[0]
    swing_lows = argrelextrema(lows.values, np.less, order=order)[0]
    return swing_highs, swing_lows

def detect_order_blocks(df, swing_highs, swing_lows, min_move_pct=MIN_OB_MOVE_PCT):
    """
    Detect Order Blocks (OBs):
    - Bullish OB: Last bearish candle before swing low, followed by strong up-move
    - Bearish OB: Last bullish candle before swing high, followed by strong down-move
    """
    obs = []
    
    for i in range(1, len(df) - 10):  # Need future data to confirm move
        # Bullish OB
        if i in swing_lows:
            prev_candle = df.iloc[i-1]
            if prev_candle['Close'] < prev_candle['Open']:  # Bearish candle
                future_high = df['High'].iloc[i:i+10].max()
                move_pct = (future_high - df['Low'].iloc[i]) / df['Low'].iloc[i] * 100
                if move_pct >= min_move_pct:
                    obs.append({
                        'type': 'Bullish',
                        'high': prev_candle['High'],
                        'low': prev_candle['Low'],
                        'index': i-1,
                        'timestamp': df.index[i-1]
                    })
        
        # Bearish OB
        if i in swing_highs:
            prev_candle = df.iloc[i-1]
            if prev_candle['Close'] > prev_candle['Open']:  # Bullish candle
                future_low = df['Low'].iloc[i:i+10].min()
                move_pct = (df['High'].iloc[i] - future_low) / df['High'].iloc[i] * 100
                if move_pct >= min_move_pct:
                    obs.append({
                        'type': 'Bearish',
                        'high': prev_candle['High'],
                        'low': prev_candle['Low'],
                        'index': i-1,
                        'timestamp': df.index[i-1]
                    })
    
    print(f"OK: Detected {len(obs)} Order Blocks ({sum(1 for ob in obs if ob['type']=='Bullish')} Bullish, {sum(1 for ob in obs if ob['type']=='Bearish')} Bearish)")
    return obs

def detect_divergence(df, rsi, swing_highs, swing_lows):
    """
    Detect RSI divergence:
    - Bullish: Price makes lower low, RSI makes higher low
    - Bearish: Price makes higher high, RSI makes lower high
    """
    divergences = []
    
    # Bearish divergence
    if len(swing_highs) >= 2:
        for i in range(len(swing_highs) - 1):
            h1, h2 = swing_highs[i], swing_highs[i+1]
            if df['High'].iloc[h2] > df['High'].iloc[h1] and rsi.iloc[h2] < rsi.iloc[h1]:
                divergences.append(('Bearish', h2))
    
    # Bullish divergence
    if len(swing_lows) >= 2:
        for i in range(len(swing_lows) - 1):
            l1, l2 = swing_lows[i], swing_lows[i+1]
            if df['Low'].iloc[l2] < df['Low'].iloc[l1] and rsi.iloc[l2] > rsi.iloc[l1]:
                divergences.append(('Bullish', l2))
    
    return divergences

def check_momentum(df, swing_highs, swing_lows):
    """Check if price is in HH/HL (bullish) or LH/LL (bearish) pattern"""
    if len(swing_highs) < 2 or len(swing_lows) < 2:
        return 'Neutral'
    
    recent_highs = swing_highs[-2:]
    recent_lows = swing_lows[-2:]
    
    hh = df['High'].iloc[recent_highs[-1]] > df['High'].iloc[recent_highs[-2]]
    hl = df['Low'].iloc[recent_lows[-1]] > df['Low'].iloc[recent_lows[-2]]
    lh = df['High'].iloc[recent_highs[-1]] < df['High'].iloc[recent_highs[-2]]
    ll = df['Low'].iloc[recent_lows[-1]] < df['Low'].iloc[recent_lows[-2]]
    
    if hh and hl:
        return 'Bullish (HH/HL)'
    elif lh and ll:
        return 'Bearish (LH/LL)'
    return 'Neutral'

def volume_confirmation(current_vol, avg_vol, multiplier=VOLUME_MULTIPLIER):
    """Check if current volume is above average"""
    return current_vol > multiplier * avg_vol

# ==================== BACKTESTING ====================
class Backtest:
    def __init__(self, df, obs, initial_capital=INITIAL_CAPITAL):
        self.df = df
        self.obs = obs
        self.capital = initial_capital
        self.equity = initial_capital
        self.position = None
        self.trades = []
        self.equity_curve = []
        
    def get_active_ob(self, price, index):
        """Find if price is within any recent OB zone"""
        for ob in reversed(self.obs):
            if ob['index'] >= index:
                continue  # OB in future
            if ob['low'] <= price <= ob['high']:
                return ob
        return None
    
    def check_signal(self, index):
        """Generate BUY/SELL signal based on confluence"""
        if index < RSI_PERIOD + 20:  # Need enough data for indicators
            return None, []
        
        price = self.df['Close'].iloc[index]
        rsi_val = self.df['RSI'].iloc[index]
        
        # Get recent data for swing/divergence check
        recent_df = self.df.iloc[:index+1]
        swing_highs, swing_lows = find_swings(recent_df['High'], recent_df['Low'])
        divergences = detect_divergence(recent_df, recent_df['RSI'], swing_highs, swing_lows)
        momentum = check_momentum(recent_df, swing_highs, swing_lows)
        
        vol_sma = self.df['Volume'].iloc[max(0, index-20):index].mean()
        high_vol = volume_confirmation(self.df['Volume'].iloc[index], vol_sma)
        
        active_ob = self.get_active_ob(price, index)
        
        if not active_ob:
            return None, []
        
        reasons = [f"Price in {active_ob['type']} OB"]
        confluence = 1
        
        # BUY confluence - BALANCED: RSI + Divergence are strong together, but not mandatory
        if active_ob['type'] == 'Bullish':
            has_oversold_rsi = rsi_val < RSI_OVERSOLD
            has_bullish_div = any(d[0] == 'Bullish' and d[1] >= index - 20 for d in divergences)
            
            # POWER COMBO: RSI + Divergence together is worth 3 confluence points
            if has_oversold_rsi and has_bullish_div:
                confluence += 3
                reasons.append(f"RSI Oversold ({rsi_val:.1f}) + Bullish Divergence [STRONG]")
            # Individual indicators still count but less
            elif has_oversold_rsi:
                confluence += 1
                reasons.append(f"RSI Oversold ({rsi_val:.1f})")
            elif has_bullish_div:
                confluence += 1
                reasons.append("Bullish Divergence")
            
            if momentum == 'Bullish (HH/HL)':
                confluence += 1
                reasons.append("Bullish Momentum")
            if high_vol:
                confluence += 1
                reasons.append("High Volume")
            
            # Trigger if we meet minimum confluence
            if confluence >= CONFLUENCE_MIN:
                return 'BUY', reasons
        
        # SELL confluence - BALANCED: RSI + Divergence are strong together
        elif active_ob['type'] == 'Bearish':
            has_overbought_rsi = rsi_val > RSI_OVERBOUGHT
            has_bearish_div = any(d[0] == 'Bearish' and d[1] >= index - 20 for d in divergences)
            
            # POWER COMBO: RSI + Divergence together is worth 3 confluence points
            if has_overbought_rsi and has_bearish_div:
                confluence += 3
                reasons.append(f"RSI Overbought ({rsi_val:.1f}) + Bearish Divergence [STRONG]")
            elif has_overbought_rsi:
                confluence += 1
                reasons.append(f"RSI Overbought ({rsi_val:.1f})")
            elif has_bearish_div:
                confluence += 1
                reasons.append("Bearish Divergence")
            
            if momentum == 'Bearish (LH/LL)':
                confluence += 1
                reasons.append("Bearish Momentum")
            if high_vol:
                confluence += 1
                reasons.append("High Volume")
            
            if confluence >= CONFLUENCE_MIN:
                return 'SELL', reasons
        
        return None, []
    
    def run(self):
        """Execute backtest"""
        print("\n" + "="*60)
        print("RUNNING BACKTEST")
        print("="*60)
        
        for i in range(RSI_PERIOD + 20, len(self.df)):
            current_price = self.df['Close'].iloc[i]
            current_time = self.df.index[i]
            
            # Check for exit conditions if in position
            if self.position:
                pnl_pct = (current_price - self.position['entry_price']) / self.position['entry_price'] * 100
                
                # Stop-loss
                if self.position['side'] == 'LONG' and pnl_pct <= -STOP_LOSS_PCT:
                    pnl = (current_price - self.position['entry_price']) * self.position['size']
                    self.equity += pnl
                    self.trades.append({
                        'entry_time': self.position['entry_time'],
                        'exit_time': current_time,
                        'side': 'LONG',
                        'entry_price': self.position['entry_price'],
                        'exit_price': current_price,
                        'pnl': pnl,
                        'pnl_pct': pnl_pct,
                        'exit_reason': 'Stop-Loss'
                    })
                    print(f"STOP-LOSS | Exit: ${current_price:.2f} | PnL: ${pnl:.2f} ({pnl_pct:.2f}%)")
                    self.position = None
                
                # Take-profit
                elif self.position['side'] == 'LONG' and pnl_pct >= TAKE_PROFIT_PCT:
                    pnl = (current_price - self.position['entry_price']) * self.position['size']
                    self.equity += pnl
                    self.trades.append({
                        'entry_time': self.position['entry_time'],
                        'exit_time': current_time,
                        'side': 'LONG',
                        'entry_price': self.position['entry_price'],
                        'exit_price': current_price,
                        'pnl': pnl,
                        'pnl_pct': pnl_pct,
                        'exit_reason': 'Take-Profit'
                    })
                    print(f"TAKE-PROFIT | Exit: ${current_price:.2f} | PnL: ${pnl:.2f} ({pnl_pct:.2f}%)")
                    self.position = None
            
            # Check for new signals if no position
            if not self.position:
                signal, reasons = self.check_signal(i)
                
                if signal == 'BUY':
                    size = POSITION_SIZE / current_price
                    self.position = {
                        'side': 'LONG',
                        'entry_price': current_price,
                        'entry_time': current_time,
                        'size': size
                    }
                    print(f"\nBUY SIGNAL @ {current_time} | Price: ${current_price:.2f}")
                    print(f"   Reasons: {', '.join(reasons)}")
            
            self.equity_curve.append(self.equity)
        
        # Close any open position at end
        if self.position:
            final_price = self.df['Close'].iloc[-1]
            pnl = (final_price - self.position['entry_price']) * self.position['size']
            self.equity += pnl
            pnl_pct = (final_price - self.position['entry_price']) / self.position['entry_price'] * 100
            self.trades.append({
                'entry_time': self.position['entry_time'],
                'exit_time': self.df.index[-1],
                'side': 'LONG',
                'entry_price': self.position['entry_price'],
                'exit_price': final_price,
                'pnl': pnl,
                'pnl_pct': pnl_pct,
                'exit_reason': 'End of backtest'
            })
            self.position = None
    
    def report(self):
        """Print performance metrics"""
        print("\n" + "="*60)
        print("BACKTEST RESULTS")
        print("="*60)
        
        if not self.trades:
            print("ERROR: No trades executed")
            return
        
        trades_df = pd.DataFrame(self.trades)
        total_trades = len(trades_df)
        winning_trades = len(trades_df[trades_df['pnl'] > 0])
        losing_trades = len(trades_df[trades_df['pnl'] <= 0])
        win_rate = winning_trades / total_trades * 100 if total_trades > 0 else 0
        
        total_pnl = trades_df['pnl'].sum()
        avg_win = trades_df[trades_df['pnl'] > 0]['pnl'].mean() if winning_trades > 0 else 0
        avg_loss = trades_df[trades_df['pnl'] <= 0]['pnl'].mean() if losing_trades > 0 else 0
        expectancy = (win_rate/100 * avg_win) + ((1 - win_rate/100) * avg_loss)
        
        equity_curve = np.array(self.equity_curve)
        peak = np.maximum.accumulate(equity_curve)
        drawdown = (equity_curve - peak) / peak * 100
        max_drawdown = drawdown.min()
        
        final_equity = self.equity
        total_return = (final_equity - INITIAL_CAPITAL) / INITIAL_CAPITAL * 100
        
        print(f"Total Trades: {total_trades}")
        print(f"Winning Trades: {winning_trades} | Losing Trades: {losing_trades}")
        print(f"Win Rate: {win_rate:.2f}%")
        print(f"Total PnL: ${total_pnl:.2f}")
        print(f"Avg Win: ${avg_win:.2f} | Avg Loss: ${avg_loss:.2f}")
        print(f"Expectancy: ${expectancy:.2f}")
        print(f"Max Drawdown: {max_drawdown:.2f}%")
        print(f"Final Equity: ${final_equity:.2f}")
        print(f"Total Return: {total_return:.2f}%")
        print("="*60)

# ==================== VISUALIZATION ====================
def plot_results(df, obs, backtest, plot_bars=MIN_PLOT_BARS):
    """Plot price chart with OBs, signals, RSI, and equity curve"""
    # Limit to last plot_bars for clarity
    plot_df = df.iloc[-plot_bars:]
    plot_start_idx = len(df) - plot_bars
    
    fig = plt.figure(figsize=(16, 10))
    gs = fig.add_gridspec(3, 1, height_ratios=[3, 1, 1], hspace=0.3)
    
    # Price chart with OBs and signals
    ax1 = fig.add_subplot(gs[0])
    ax1.plot(plot_df.index, plot_df['Close'], label='Close', color='black', linewidth=1.5)
    
    # Plot Order Blocks
    plotted_obs = {'Bullish': False, 'Bearish': False}
    for ob in obs:
        if ob['index'] >= plot_start_idx:
            color = 'green' if ob['type'] == 'Bullish' else 'red'
            alpha = 0.2
            label = f"{ob['type']} OB" if not plotted_obs[ob['type']] else ""
            ax1.axhspan(ob['low'], ob['high'], 
                       xmin=(ob['timestamp'] - plot_df.index[0]).total_seconds() / (plot_df.index[-1] - plot_df.index[0]).total_seconds(),
                       xmax=1,
                       alpha=alpha, color=color, label=label)
            plotted_obs[ob['type']] = True
    
    # Plot trade signals
    if backtest.trades:
        trades_df = pd.DataFrame(backtest.trades)
        buy_signals = trades_df[trades_df['entry_time'] >= plot_df.index[0]]
        for _, trade in buy_signals.iterrows():
            ax1.scatter(trade['entry_time'], trade['entry_price'], 
                       color='lime', marker='^', s=150, zorder=5, edgecolors='darkgreen', linewidths=2)
            ax1.scatter(trade['exit_time'], trade['exit_price'], 
                       color='red' if trade['pnl'] < 0 else 'blue', 
                       marker='v', s=150, zorder=5, edgecolors='darkred' if trade['pnl'] < 0 else 'darkblue', linewidths=2)
    
    ax1.set_title(f"{SYMBOL} {TIMEFRAME} - Order Block Strategy (Last {len(plot_df)} bars)", fontsize=14, fontweight='bold')
    ax1.set_ylabel('Price (USD)', fontsize=12)
    ax1.legend(loc='upper left')
    ax1.grid(True, alpha=0.3)
    
    # RSI
    ax2 = fig.add_subplot(gs[1], sharex=ax1)
    ax2.plot(plot_df.index, plot_df['RSI'], label='RSI', color='purple', linewidth=1.5)
    ax2.axhline(RSI_OVERBOUGHT, color='r', linestyle='--', alpha=0.7, label='Overbought')
    ax2.axhline(RSI_OVERSOLD, color='g', linestyle='--', alpha=0.7, label='Oversold')
    ax2.fill_between(plot_df.index, RSI_OVERSOLD, plot_df['RSI'], where=(plot_df['RSI'] < RSI_OVERSOLD), alpha=0.3, color='green')
    ax2.fill_between(plot_df.index, RSI_OVERBOUGHT, plot_df['RSI'], where=(plot_df['RSI'] > RSI_OVERBOUGHT), alpha=0.3, color='red')
    ax2.set_ylabel('RSI', fontsize=12)
    ax2.set_ylim(0, 100)
    ax2.legend(loc='upper left')
    ax2.grid(True, alpha=0.3)
    
    # Equity curve
    ax3 = fig.add_subplot(gs[2], sharex=ax1)
    equity_curve = [INITIAL_CAPITAL] * (len(df) - len(backtest.equity_curve)) + backtest.equity_curve
    plot_equity = equity_curve[-plot_bars:]
    ax3.plot(plot_df.index, plot_equity, label='Equity', color='darkblue', linewidth=2)
    ax3.axhline(INITIAL_CAPITAL, color='gray', linestyle='--', alpha=0.5, label='Initial Capital')
    ax3.fill_between(plot_df.index, INITIAL_CAPITAL, plot_equity, 
                     where=(np.array(plot_equity) >= INITIAL_CAPITAL), alpha=0.3, color='green')
    ax3.fill_between(plot_df.index, INITIAL_CAPITAL, plot_equity, 
                     where=(np.array(plot_equity) < INITIAL_CAPITAL), alpha=0.3, color='red')
    ax3.set_xlabel('Time', fontsize=12)
    ax3.set_ylabel('Equity ($)', fontsize=12)
    ax3.legend(loc='upper left')
    ax3.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()

# ==================== MAIN ====================
def main():
    print("="*60)
    print("CRYPTO ORDER BLOCK TRADING BOT")
    print("="*60)
    print(f"Symbol: {SYMBOL}")
    print(f"Timeframe: {TIMEFRAME}")
    print(f"Strategy: OB + RSI + Divergence + Volume + Momentum")
    print(f"Risk: SL={STOP_LOSS_PCT}% | TP={TAKE_PROFIT_PCT}%")
    print("="*60 + "\n")
    
    # Fetch data
    df = fetch_crypto_data()
    
    # Calculate indicators
    print("\nCalculating indicators...")
    df['RSI'] = calculate_rsi(df['Close'])
    swing_highs, swing_lows = find_swings(df['High'], df['Low'])
    print(f"OK: Found {len(swing_highs)} swing highs and {len(swing_lows)} swing lows")
    
    # Detect Order Blocks
    obs = detect_order_blocks(df, swing_highs, swing_lows)
    
    # Run backtest
    backtest = Backtest(df, obs)
    backtest.run()
    backtest.report()
    
    # Visualize
    print(f"\nGenerating chart with {min(MIN_PLOT_BARS, len(df))} bars...")
    plot_results(df, obs, backtest)

if __name__ == "__main__":
    main()
