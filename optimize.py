"""
Parameter Optimization Script
Tests different combinations of stop-loss, take-profit, and confluence requirements
"""

import pandas as pd
import numpy as np
from orderblock_bot import (
    fetch_crypto_data, calculate_rsi, find_swings, detect_order_blocks, Backtest
)
import warnings
warnings.filterwarnings('ignore')

# Parameter ranges to test
SL_RANGE = [1.5, 2.0, 2.5, 3.0]
TP_RANGE = [3.0, 4.0, 5.0, 6.0]
CONFLUENCE_RANGE = [2, 3, 4]

def run_backtest_with_params(df, obs, stop_loss, take_profit, confluence_min):
    """Run backtest with specific parameters"""
    
    # Temporarily modify global params (hacky but works for testing)
    import orderblock_bot
    original_sl = orderblock_bot.STOP_LOSS_PCT
    original_tp = orderblock_bot.TAKE_PROFIT_PCT
    original_conf = orderblock_bot.CONFLUENCE_MIN
    
    orderblock_bot.STOP_LOSS_PCT = stop_loss
    orderblock_bot.TAKE_PROFIT_PCT = take_profit
    orderblock_bot.CONFLUENCE_MIN = confluence_min
    
    # Run backtest
    backtest = Backtest(df, obs)
    backtest.run()
    
    # Restore original params
    orderblock_bot.STOP_LOSS_PCT = original_sl
    orderblock_bot.TAKE_PROFIT_PCT = original_tp
    orderblock_bot.CONFLUENCE_MIN = original_conf
    
    # Calculate metrics
    if not backtest.trades:
        return None
    
    trades_df = pd.DataFrame(backtest.trades)
    total_trades = len(trades_df)
    winning_trades = len(trades_df[trades_df['pnl'] > 0])
    win_rate = winning_trades / total_trades * 100 if total_trades > 0 else 0
    total_pnl = trades_df['pnl'].sum()
    total_return = (backtest.equity - 10000) / 10000 * 100
    
    equity_curve = np.array(backtest.equity_curve)
    peak = np.maximum.accumulate(equity_curve)
    drawdown = (equity_curve - peak) / peak * 100
    max_drawdown = drawdown.min()
    
    # Sharpe-like metric (simplified)
    returns = trades_df['pnl']
    sharpe = returns.mean() / returns.std() if returns.std() > 0 else 0
    
    return {
        'SL': stop_loss,
        'TP': take_profit,
        'Conf': confluence_min,
        'Trades': total_trades,
        'Win_Rate': win_rate,
        'Total_PnL': total_pnl,
        'Return_%': total_return,
        'Max_DD_%': max_drawdown,
        'Sharpe': sharpe,
        'Final_Equity': backtest.equity
    }

def main():
    print("="*80)
    print("PARAMETER OPTIMIZATION")
    print("="*80)
    
    # Load data once
    print("\nLoading data...")
    df = fetch_crypto_data()
    df['RSI'] = calculate_rsi(df['Close'])
    swing_highs, swing_lows = find_swings(df['High'], df['Low'])
    obs = detect_order_blocks(df, swing_highs, swing_lows)
    
    print(f"Testing {len(SL_RANGE)} SL × {len(TP_RANGE)} TP × {len(CONFLUENCE_RANGE)} Confluence = {len(SL_RANGE) * len(TP_RANGE) * len(CONFLUENCE_RANGE)} combinations")
    print("This may take 1-2 minutes...\n")
    
    # Test all combinations
    results = []
    total_tests = len(SL_RANGE) * len(TP_RANGE) * len(CONFLUENCE_RANGE)
    current = 0
    
    for sl in SL_RANGE:
        for tp in TP_RANGE:
            for conf in CONFLUENCE_RANGE:
                current += 1
                print(f"Testing {current}/{total_tests}: SL={sl}%, TP={tp}%, Conf={conf}", end='\r')
                
                result = run_backtest_with_params(df, obs, sl, tp, conf)
                if result:
                    results.append(result)
    
    print("\n" + "="*80)
    
    # Create results dataframe
    results_df = pd.DataFrame(results)
    results_df = results_df.sort_values('Return_%', ascending=False)
    
    # Display top 10 by return
    print("\nTOP 10 PARAMETER SETS BY RETURN:")
    print("="*80)
    print(results_df.head(10).to_string(index=False))
    
    # Display top 10 by Sharpe
    print("\n\nTOP 10 PARAMETER SETS BY RISK-ADJUSTED RETURN (Sharpe):")
    print("="*80)
    results_df_sharpe = results_df.sort_values('Sharpe', ascending=False)
    print(results_df_sharpe.head(10).to_string(index=False))
    
    # Best overall (balanced)
    print("\n\nRECOMMENDED PARAMETERS (Balanced):")
    print("="*80)
    # Filter for reasonable trade count and win rate
    filtered = results_df[(results_df['Trades'] >= 10) & (results_df['Win_Rate'] >= 40)]
    if not filtered.empty:
        best = filtered.sort_values('Return_%', ascending=False).iloc[0]
        print(f"Stop Loss: {best['SL']}%")
        print(f"Take Profit: {best['TP']}%")
        print(f"Min Confluence: {int(best['Conf'])}")
        print(f"Expected Return: {best['Return_%']:.2f}%")
        print(f"Win Rate: {best['Win_Rate']:.2f}%")
        print(f"Max Drawdown: {best['Max_DD_%']:.2f}%")
        print(f"Total Trades: {int(best['Trades'])}")
    else:
        print("⚠ No parameter sets met minimum criteria (10+ trades, 40%+ win rate)")
    
    # Save results
    results_df.to_csv('optimization_results.csv', index=False)
    print("\n✓ Full results saved to optimization_results.csv")
    print("="*80)

if __name__ == "__main__":
    main()
