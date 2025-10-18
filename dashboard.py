"""
Interactive Web Dashboard for Trading Bot
Real-time monitoring and control panel
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import matplotlib.dates as mdates
from datetime import datetime, timedelta

class TradingDashboard:
    """
    Interactive dashboard showing:
    - Live price chart with signals
    - Equity curve
    - Performance metrics
    - Recent trades table
    - Risk metrics
    """
    
    def __init__(self, figsize=(18, 12)):
        self.fig = plt.figure(figsize=figsize, facecolor='#1e1e1e')
        self.setup_layout()
        
    def setup_layout(self):
        """Setup dashboard layout"""
        # Create grid
        gs = self.fig.add_gridspec(4, 3, hspace=0.4, wspace=0.3,
                                   left=0.05, right=0.95, top=0.95, bottom=0.05)
        
        # Main price chart (top, spans 2 columns)
        self.ax_price = self.fig.add_subplot(gs[0:2, 0:2])
        self.ax_price.set_facecolor('#2d2d2d')
        self.ax_price.set_title('Price Chart with Signals', color='white', fontsize=14, fontweight='bold')
        
        # Volume chart (below price)
        self.ax_volume = self.fig.add_subplot(gs[2, 0:2], sharex=self.ax_price)
        self.ax_volume.set_facecolor('#2d2d2d')
        self.ax_volume.set_title('Volume', color='white', fontsize=10)
        
        # RSI chart
        self.ax_rsi = self.fig.add_subplot(gs[3, 0:2], sharex=self.ax_price)
        self.ax_rsi.set_facecolor('#2d2d2d')
        self.ax_rsi.set_title('RSI', color='white', fontsize=10)
        
        # Equity curve (top right)
        self.ax_equity = self.fig.add_subplot(gs[0, 2])
        self.ax_equity.set_facecolor('#2d2d2d')
        self.ax_equity.set_title('Equity Curve', color='white', fontsize=12, fontweight='bold')
        
        # Win rate pie chart
        self.ax_winrate = self.fig.add_subplot(gs[1, 2])
        self.ax_winrate.set_facecolor('#2d2d2d')
        self.ax_winrate.set_title('Win Rate', color='white', fontsize=12, fontweight='bold')
        
        # Performance metrics
        self.ax_metrics = self.fig.add_subplot(gs[2, 2])
        self.ax_metrics.set_facecolor('#2d2d2d')
        self.ax_metrics.axis('off')
        
        # Recent trades table
        self.ax_trades = self.fig.add_subplot(gs[3, 2])
        self.ax_trades.set_facecolor('#2d2d2d')
        self.ax_trades.axis('off')
        
    def plot_price_chart(self, df, signals, obs, current_index=None):
        """Plot price with order blocks and signals"""
        self.ax_price.clear()
        self.ax_price.set_facecolor('#2d2d2d')
        
        # Plot candlesticks (simplified as line)
        self.ax_price.plot(df.index, df['Close'], color='#00ff88', linewidth=1.5, label='Price', zorder=5)
        
        # Plot Order Blocks
        for ob in obs:
            if ob['index'] < len(df):
                color = '#00ff0033' if ob['type'] == 'Bullish' else '#ff000033'
                edge_color = '#00ff00' if ob['type'] == 'Bullish' else '#ff0000'
                self.ax_price.axhspan(ob['low'], ob['high'], 
                                     xmin=(df.index[ob['index']] - df.index[0]).total_seconds() / 
                                          (df.index[-1] - df.index[0]).total_seconds(),
                                     xmax=1, alpha=0.3, color=color, edgecolor=edge_color, linewidth=0.5, zorder=1)
        
        # Plot signals
        for sig in signals:
            if sig['type'] == 'BUY':
                self.ax_price.scatter(sig['time'], sig['price'], color='lime', marker='^', 
                                     s=200, zorder=10, edgecolors='darkgreen', linewidths=2)
            elif sig['type'] == 'SELL':
                self.ax_price.scatter(sig['time'], sig['price'], color='red', marker='v',
                                     s=200, zorder=10, edgecolors='darkred', linewidths=2)
            elif sig['type'] == 'TP':
                self.ax_price.scatter(sig['time'], sig['price'], color='blue', marker='v',
                                     s=150, zorder=10, edgecolors='darkblue', linewidths=2)
            elif sig['type'] == 'SL':
                self.ax_price.scatter(sig['time'], sig['price'], color='orange', marker='v',
                                     s=150, zorder=10, edgecolors='darkorange', linewidths=2)
        
        # Current price line
        if current_index and current_index < len(df):
            current_price = df['Close'].iloc[current_index]
            self.ax_price.axhline(current_price, color='yellow', linestyle='--', alpha=0.7, linewidth=2, zorder=8)
            self.ax_price.text(df.index[-1], current_price, f'  ${current_price:.2f}', 
                              color='yellow', fontsize=10, va='center', fontweight='bold')
        
        self.ax_price.grid(True, alpha=0.2, color='gray')
        self.ax_price.tick_params(colors='white')
        self.ax_price.set_ylabel('Price (USD)', color='white', fontsize=10)
        
    def plot_volume(self, df):
        """Plot volume bars"""
        self.ax_volume.clear()
        self.ax_volume.set_facecolor('#2d2d2d')
        
        colors = ['#00ff88' if df['Close'].iloc[i] >= df['Open'].iloc[i] else '#ff4444' 
                 for i in range(len(df))]
        self.ax_volume.bar(df.index, df['Volume'], color=colors, alpha=0.5, width=0.02)
        
        self.ax_volume.tick_params(colors='white')
        self.ax_volume.set_ylabel('Volume', color='white', fontsize=9)
        self.ax_volume.grid(True, alpha=0.2, color='gray')
        
    def plot_rsi(self, df):
        """Plot RSI indicator"""
        self.ax_rsi.clear()
        self.ax_rsi.set_facecolor('#2d2d2d')
        
        self.ax_rsi.plot(df.index, df['RSI'], color='#bb86fc', linewidth=1.5, label='RSI')
        self.ax_rsi.axhline(70, color='red', linestyle='--', alpha=0.5, linewidth=1)
        self.ax_rsi.axhline(30, color='green', linestyle='--', alpha=0.5, linewidth=1)
        self.ax_rsi.fill_between(df.index, 30, df['RSI'], where=(df['RSI'] < 30), 
                                alpha=0.3, color='green', interpolate=True)
        self.ax_rsi.fill_between(df.index, 70, df['RSI'], where=(df['RSI'] > 70),
                                alpha=0.3, color='red', interpolate=True)
        
        self.ax_rsi.set_ylim(0, 100)
        self.ax_rsi.tick_params(colors='white')
        self.ax_rsi.set_ylabel('RSI', color='white', fontsize=9)
        self.ax_rsi.grid(True, alpha=0.2, color='gray')
        
    def plot_equity_curve(self, equity_history, initial_capital=10000):
        """Plot equity curve"""
        self.ax_equity.clear()
        self.ax_equity.set_facecolor('#2d2d2d')
        
        if len(equity_history) < 2:
            equity_history = [initial_capital] * 10
        
        x = range(len(equity_history))
        self.ax_equity.plot(x, equity_history, color='#00ff88', linewidth=2)
        self.ax_equity.axhline(initial_capital, color='gray', linestyle='--', alpha=0.5, linewidth=1)
        self.ax_equity.fill_between(x, initial_capital, equity_history,
                                    where=(np.array(equity_history) >= initial_capital),
                                    alpha=0.3, color='green', interpolate=True)
        self.ax_equity.fill_between(x, initial_capital, equity_history,
                                    where=(np.array(equity_history) < initial_capital),
                                    alpha=0.3, color='red', interpolate=True)
        
        final_equity = equity_history[-1]
        pnl_pct = (final_equity - initial_capital) / initial_capital * 100
        color = '#00ff88' if pnl_pct >= 0 else '#ff4444'
        self.ax_equity.text(0.5, 0.95, f'${final_equity:,.2f}\n({pnl_pct:+.2f}%)',
                           transform=self.ax_equity.transAxes, ha='center', va='top',
                           fontsize=14, fontweight='bold', color=color)
        
        self.ax_equity.tick_params(colors='white', labelsize=8)
        self.ax_equity.grid(True, alpha=0.2, color='gray')
        
    def plot_win_rate_pie(self, wins, losses):
        """Plot win rate pie chart"""
        self.ax_winrate.clear()
        self.ax_winrate.set_facecolor('#2d2d2d')
        
        if wins + losses == 0:
            wins, losses = 1, 1
        
        sizes = [wins, losses]
        colors = ['#00ff88', '#ff4444']
        explode = (0.05, 0.05)
        
        wedges, texts, autotexts = self.ax_winrate.pie(sizes, explode=explode, colors=colors,
                                                        autopct='%1.1f%%', startangle=90,
                                                        textprops={'color': 'white', 'fontsize': 10})
        
        for autotext in autotexts:
            autotext.set_fontweight('bold')
        
        win_rate = wins / (wins + losses) * 100
        self.ax_winrate.text(0, -1.3, f'Win Rate: {win_rate:.1f}%\n{wins}W / {losses}L',
                            ha='center', fontsize=11, color='white', fontweight='bold')
        
    def display_metrics(self, metrics):
        """Display performance metrics"""
        self.ax_metrics.clear()
        self.ax_metrics.set_facecolor('#2d2d2d')
        self.ax_metrics.axis('off')
        
        metrics_text = f"""
PERFORMANCE METRICS

Total Trades: {metrics.get('total_trades', 0)}
Avg Win: {metrics.get('avg_win', 0):.2f}%
Avg Loss: {metrics.get('avg_loss', 0):.2f}%
Expectancy: ${metrics.get('expectancy', 0):.2f}
Sharpe: {metrics.get('sharpe', 0):.2f}
Max DD: {metrics.get('max_dd', 0):.2f}%

Best Trade: ${metrics.get('best_trade', 0):.2f}
Worst Trade: ${metrics.get('worst_trade', 0):.2f}
Avg Duration: {metrics.get('avg_duration', 0):.1f}h
"""
        
        self.ax_metrics.text(0.1, 0.95, metrics_text, transform=self.ax_metrics.transAxes,
                            fontsize=9, color='white', va='top', family='monospace',
                            bbox=dict(boxstyle='round', facecolor='#1a1a1a', alpha=0.8))
        
    def display_recent_trades(self, trades):
        """Display recent trades table"""
        self.ax_trades.clear()
        self.ax_trades.set_facecolor('#2d2d2d')
        self.ax_trades.axis('off')
        
        if not trades:
            self.ax_trades.text(0.5, 0.5, 'No trades yet', transform=self.ax_trades.transAxes,
                               ha='center', va='center', fontsize=10, color='gray')
            return
        
        # Show last 5 trades
        recent = trades[-5:]
        
        table_text = "RECENT TRADES\n\n"
        for i, trade in enumerate(reversed(recent), 1):
            pnl_color = '#00ff88' if trade['pnl'] > 0 else '#ff4444'
            exit_reason = trade.get('exit_reason', 'N/A')[:8]
            table_text += f"{i}. {exit_reason:8s} | ${trade['pnl']:6.2f} | {trade['pnl_pct']:+5.2f}%\n"
        
        self.ax_trades.text(0.1, 0.95, table_text, transform=self.ax_trades.transAxes,
                           fontsize=8, color='white', va='top', family='monospace',
                           bbox=dict(boxstyle='round', facecolor='#1a1a1a', alpha=0.8))
        
    def update(self, df, signals, obs, equity_history, metrics, trades, current_index=None):
        """Update all dashboard components"""
        self.plot_price_chart(df, signals, obs, current_index)
        self.plot_volume(df)
        self.plot_rsi(df)
        self.plot_equity_curve(equity_history)
        self.plot_win_rate_pie(metrics.get('wins', 0), metrics.get('losses', 0))
        self.display_metrics(metrics)
        self.display_recent_trades(trades)
        
        plt.tight_layout()
        
    def show(self):
        """Display dashboard"""
        plt.show()

# ==================== EXAMPLE USAGE ====================
if __name__ == "__main__":
    print("Trading Dashboard Module")
    print("="*60)
    
    # Generate sample data
    dates = pd.date_range(start='2025-10-01', periods=100, freq='1H')
    df = pd.DataFrame({
        'Open': 2500 + np.random.randn(100).cumsum() * 10,
        'High': 2500 + np.random.randn(100).cumsum() * 10 + 20,
        'Low': 2500 + np.random.randn(100).cumsum() * 10 - 20,
        'Close': 2500 + np.random.randn(100).cumsum() * 10,
        'Volume': np.random.uniform(5000, 15000, 100),
        'RSI': 50 + np.random.randn(100).cumsum() * 3,
    }, index=dates)
    
    # Sample signals
    signals = [
        {'type': 'BUY', 'time': dates[10], 'price': df['Close'].iloc[10]},
        {'type': 'TP', 'time': dates[20], 'price': df['Close'].iloc[20]},
        {'type': 'BUY', 'time': dates[30], 'price': df['Close'].iloc[30]},
        {'type': 'SL', 'time': dates[35], 'price': df['Close'].iloc[35]},
    ]
    
    # Sample order blocks
    obs = [
        {'type': 'Bullish', 'high': 2520, 'low': 2500, 'index': 5},
        {'type': 'Bearish', 'high': 2550, 'low': 2530, 'index': 25},
    ]
    
    # Sample equity
    equity_history = [10000 + i * 10 + np.random.randn() * 50 for i in range(100)]
    
    # Sample metrics
    metrics = {
        'total_trades': 15,
        'wins': 9,
        'losses': 6,
        'avg_win': 4.5,
        'avg_loss': -2.3,
        'expectancy': 1.2,
        'sharpe': 1.5,
        'max_dd': -2.1,
        'best_trade': 125.50,
        'worst_trade': -65.25,
        'avg_duration': 4.5,
    }
    
    # Sample trades
    trades = [
        {'pnl': 100, 'pnl_pct': 4.0, 'exit_reason': 'Take-Profit'},
        {'pnl': -50, 'pnl_pct': -2.0, 'exit_reason': 'Stop-Loss'},
        {'pnl': 75, 'pnl_pct': 3.0, 'exit_reason': 'Take-Profit'},
    ]
    
    # Create and show dashboard
    dashboard = TradingDashboard()
    dashboard.update(df, signals, obs, equity_history, metrics, trades, current_index=99)
    dashboard.show()
    
    print("\nDashboard displayed!")
    print("Use this in your trading bot for real-time monitoring.")
