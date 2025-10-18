"""
Intelligent Trade Analyzer and Auto-Optimizer
Analyzes losing patterns and suggests/applies optimal parameters
"""

import pandas as pd
import numpy as np
from orderblock_bot import (
    fetch_crypto_data, calculate_rsi, find_swings, detect_order_blocks, Backtest
)
import warnings
warnings.filterwarnings('ignore')

class TradeAnalyzer:
    """Analyze trades to find patterns in losses"""
    
    def __init__(self, trades_df):
        self.trades = trades_df
        self.losing_trades = trades_df[trades_df['pnl'] < 0]
        self.winning_trades = trades_df[trades_df['pnl'] > 0]
    
    def analyze_loss_patterns(self):
        """Identify why trades are losing"""
        insights = {
            'total_trades': len(self.trades),
            'wins': len(self.winning_trades),
            'losses': len(self.losing_trades),
            'win_rate': len(self.winning_trades) / len(self.trades) * 100 if len(self.trades) > 0 else 0,
            'avg_win': self.winning_trades['pnl'].mean() if len(self.winning_trades) > 0 else 0,
            'avg_loss': self.losing_trades['pnl'].mean() if len(self.losing_trades) > 0 else 0,
            'issues': []
        }
        
        # Issue 1: Win rate too low?
        if insights['win_rate'] < 40:
            insights['issues'].append({
                'type': 'LOW_WIN_RATE',
                'severity': 'HIGH',
                'description': f"Win rate {insights['win_rate']:.1f}% is too low (target: 40%+)",
                'recommendation': 'Increase CONFLUENCE_MIN to be more selective'
            })
        
        # Issue 2: Average loss bigger than average win?
        if abs(insights['avg_loss']) > abs(insights['avg_win']):
            insights['issues'].append({
                'type': 'POOR_RR_RATIO',
                'severity': 'HIGH',
                'description': f"Avg loss ${insights['avg_loss']:.2f} > Avg win ${insights['avg_win']:.2f}",
                'recommendation': 'Tighten STOP_LOSS or increase TAKE_PROFIT for better R:R'
            })
        
        # Issue 3: Too many quick stop-outs?
        if len(self.losing_trades) > 0:
            sl_hits = len(self.losing_trades[self.losing_trades['exit_reason'] == 'Stop-Loss'])
            if sl_hits / len(self.trades) > 0.5:
                insights['issues'].append({
                    'type': 'EXCESSIVE_STOPOUTS',
                    'severity': 'MEDIUM',
                    'description': f"{sl_hits}/{len(self.trades)} trades hit stop-loss ({sl_hits/len(self.trades)*100:.1f}%)",
                    'recommendation': 'Widen STOP_LOSS or improve entry timing'
                })
        
        # Issue 4: Not enough trades?
        if len(self.trades) < 10:
            insights['issues'].append({
                'type': 'LOW_TRADE_COUNT',
                'severity': 'MEDIUM',
                'description': f"Only {len(self.trades)} trades (need 10+ for statistical significance)",
                'recommendation': 'Lower CONFLUENCE_MIN or MIN_OB_MOVE_PCT'
            })
        
        # Issue 5: Excessive trades?
        if len(self.trades) > 50:
            insights['issues'].append({
                'type': 'OVERTRADING',
                'severity': 'LOW',
                'description': f"{len(self.trades)} trades may indicate overtrading",
                'recommendation': 'Increase CONFLUENCE_MIN for quality over quantity'
            })
        
        return insights
    
    def suggest_parameters(self, current_params):
        """Suggest optimal parameters based on analysis"""
        insights = self.analyze_loss_patterns()
        suggestions = current_params.copy()
        changes = []
        
        for issue in insights['issues']:
            if issue['type'] == 'LOW_WIN_RATE':
                suggestions['CONFLUENCE_MIN'] = min(current_params['CONFLUENCE_MIN'] + 1, 4)
                changes.append(f"CONFLUENCE_MIN: {current_params['CONFLUENCE_MIN']} -> {suggestions['CONFLUENCE_MIN']}")
            
            elif issue['type'] == 'POOR_RR_RATIO':
                # Improve reward:risk
                suggestions['STOP_LOSS_PCT'] = max(current_params['STOP_LOSS_PCT'] - 0.5, 1.0)
                suggestions['TAKE_PROFIT_PCT'] = min(current_params['TAKE_PROFIT_PCT'] + 1.0, 8.0)
                changes.append(f"STOP_LOSS_PCT: {current_params['STOP_LOSS_PCT']}% -> {suggestions['STOP_LOSS_PCT']}%")
                changes.append(f"TAKE_PROFIT_PCT: {current_params['TAKE_PROFIT_PCT']}% -> {suggestions['TAKE_PROFIT_PCT']}%")
            
            elif issue['type'] == 'EXCESSIVE_STOPOUTS':
                suggestions['STOP_LOSS_PCT'] = min(current_params['STOP_LOSS_PCT'] + 0.5, 4.0)
                changes.append(f"STOP_LOSS_PCT: {current_params['STOP_LOSS_PCT']}% -> {suggestions['STOP_LOSS_PCT']}%")
            
            elif issue['type'] == 'LOW_TRADE_COUNT':
                suggestions['CONFLUENCE_MIN'] = max(current_params['CONFLUENCE_MIN'] - 1, 2)
                suggestions['MIN_OB_MOVE_PCT'] = max(current_params['MIN_OB_MOVE_PCT'] - 0.5, 1.0)
                changes.append(f"CONFLUENCE_MIN: {current_params['CONFLUENCE_MIN']} -> {suggestions['CONFLUENCE_MIN']}")
                changes.append(f"MIN_OB_MOVE_PCT: {current_params['MIN_OB_MOVE_PCT']}% -> {suggestions['MIN_OB_MOVE_PCT']}%")
            
            elif issue['type'] == 'OVERTRADING':
                suggestions['CONFLUENCE_MIN'] = min(current_params['CONFLUENCE_MIN'] + 1, 4)
                changes.append(f"CONFLUENCE_MIN: {current_params['CONFLUENCE_MIN']} -> {suggestions['CONFLUENCE_MIN']}")
        
        return suggestions, changes, insights


class AdaptiveOptimizer:
    """Run multiple backtests and find optimal parameters through analysis"""
    
    def __init__(self, df, obs):
        self.df = df
        self.obs = obs
        self.results = []
    
    def test_params(self, stop_loss, take_profit, confluence_min, min_ob_move):
        """Test specific parameter set"""
        import orderblock_bot
        
        # Temporarily override params
        orig_sl = orderblock_bot.STOP_LOSS_PCT
        orig_tp = orderblock_bot.TAKE_PROFIT_PCT
        orig_conf = orderblock_bot.CONFLUENCE_MIN
        orig_ob = orderblock_bot.MIN_OB_MOVE_PCT
        
        orderblock_bot.STOP_LOSS_PCT = stop_loss
        orderblock_bot.TAKE_PROFIT_PCT = take_profit
        orderblock_bot.CONFLUENCE_MIN = confluence_min
        orderblock_bot.MIN_OB_MOVE_PCT = min_ob_move
        
        # Recompute OBs if MIN_OB_MOVE_PCT changed
        if min_ob_move != orig_ob:
            swing_highs, swing_lows = find_swings(self.df['High'], self.df['Low'])
            obs = detect_order_blocks(self.df, swing_highs, swing_lows, min_move_pct=min_ob_move)
        else:
            obs = self.obs
        
        # Run backtest
        backtest = Backtest(self.df, obs)
        backtest.run()
        
        # Restore params
        orderblock_bot.STOP_LOSS_PCT = orig_sl
        orderblock_bot.TAKE_PROFIT_PCT = orig_tp
        orderblock_bot.CONFLUENCE_MIN = orig_conf
        orderblock_bot.MIN_OB_MOVE_PCT = orig_ob
        
        # Analyze results
        if not backtest.trades:
            return None
        
        trades_df = pd.DataFrame(backtest.trades)
        analyzer = TradeAnalyzer(trades_df)
        insights = analyzer.analyze_loss_patterns()
        
        total_pnl = trades_df['pnl'].sum()
        total_return = (backtest.equity - 10000) / 10000 * 100
        
        # Calculate quality score (balance return, win rate, and trade count)
        quality_score = (
            total_return * 0.4 +                    # 40% weight on return
            insights['win_rate'] * 0.3 +            # 30% weight on win rate
            min(len(trades_df) / 20, 1) * 10       # 10% weight on having enough trades
        )
        
        return {
            'SL': stop_loss,
            'TP': take_profit,
            'Conf': confluence_min,
            'OB_Move': min_ob_move,
            'Trades': len(trades_df),
            'Win_Rate': insights['win_rate'],
            'Total_PnL': total_pnl,
            'Return_%': total_return,
            'Avg_Win': insights['avg_win'],
            'Avg_Loss': insights['avg_loss'],
            'Quality_Score': quality_score,
            'Issues': len(insights['issues'])
        }
    
    def adaptive_search(self, initial_params, max_iterations=10):
        """Adaptively search for best parameters"""
        print("="*80)
        print("ADAPTIVE PARAMETER OPTIMIZATION")
        print("="*80)
        print("Using intelligent search based on trade analysis...\n")
        
        current_params = initial_params.copy()
        best_result = None
        best_score = -float('inf')
        iteration = 0
        
        while iteration < max_iterations:
            iteration += 1
            print(f"\nIteration {iteration}/{max_iterations}")
            print(f"Testing: SL={current_params['STOP_LOSS_PCT']}%, TP={current_params['TAKE_PROFIT_PCT']}%, "
                  f"Conf={current_params['CONFLUENCE_MIN']}, OB={current_params['MIN_OB_MOVE_PCT']}%")
            
            result = self.test_params(
                current_params['STOP_LOSS_PCT'],
                current_params['TAKE_PROFIT_PCT'],
                current_params['CONFLUENCE_MIN'],
                current_params['MIN_OB_MOVE_PCT']
            )
            
            if result is None:
                print("  -> No trades generated, adjusting parameters...")
                current_params['CONFLUENCE_MIN'] = max(current_params['CONFLUENCE_MIN'] - 1, 2)
                continue
            
            self.results.append(result)
            print(f"  -> {result['Trades']} trades | {result['Win_Rate']:.1f}% win rate | "
                  f"{result['Return_%']:.2f}% return | Quality: {result['Quality_Score']:.2f}")
            
            if result['Quality_Score'] > best_score:
                best_score = result['Quality_Score']
                best_result = result
                print(f"  *** NEW BEST! ***")
            
            # Analyze current results and get suggestions
            import orderblock_bot
            orderblock_bot.STOP_LOSS_PCT = current_params['STOP_LOSS_PCT']
            orderblock_bot.TAKE_PROFIT_PCT = current_params['TAKE_PROFIT_PCT']
            orderblock_bot.CONFLUENCE_MIN = current_params['CONFLUENCE_MIN']
            orderblock_bot.MIN_OB_MOVE_PCT = current_params['MIN_OB_MOVE_PCT']
            
            backtest = Backtest(self.df, self.obs)
            backtest.run()
            
            if not backtest.trades:
                break
            
            trades_df = pd.DataFrame(backtest.trades)
            analyzer = TradeAnalyzer(trades_df)
            new_params, changes, insights = analyzer.suggest_parameters(current_params)
            
            if changes and new_params != current_params:
                print(f"  Analysis suggests: {', '.join(changes)}")
                current_params = new_params
            else:
                print(f"  No further improvements suggested, trying variations...")
                # Try some variations
                if iteration < max_iterations - 2:
                    # Try tighter SL with higher TP
                    current_params['STOP_LOSS_PCT'] = max(current_params['STOP_LOSS_PCT'] - 0.5, 1.0)
                    current_params['TAKE_PROFIT_PCT'] = min(current_params['TAKE_PROFIT_PCT'] + 1.0, 8.0)
                elif iteration < max_iterations - 1:
                    # Try wider SL
                    current_params['STOP_LOSS_PCT'] = min(initial_params['STOP_LOSS_PCT'] + 1.0, 4.0)
                else:
                    break
        
        return best_result, self.results


def main():
    print("="*80)
    print("INTELLIGENT BOT OPTIMIZER")
    print("="*80)
    print("This tool will:")
    print("1. Analyze current bot performance")
    print("2. Identify patterns in losing trades")
    print("3. Automatically optimize parameters")
    print("4. Generate updated bot configuration")
    print("="*80 + "\n")
    
    # Load data
    print("Loading data...")
    df = fetch_crypto_data()
    df['RSI'] = calculate_rsi(df['Close'])
    swing_highs, swing_lows = find_swings(df['High'], df['Low'])
    obs = detect_order_blocks(df, swing_highs, swing_lows)
    
    # Current parameters
    from orderblock_bot import STOP_LOSS_PCT, TAKE_PROFIT_PCT, CONFLUENCE_MIN, MIN_OB_MOVE_PCT
    
    current_params = {
        'STOP_LOSS_PCT': STOP_LOSS_PCT,
        'TAKE_PROFIT_PCT': TAKE_PROFIT_PCT,
        'CONFLUENCE_MIN': CONFLUENCE_MIN,
        'MIN_OB_MOVE_PCT': MIN_OB_MOVE_PCT
    }
    
    print("\nCURRENT PARAMETERS:")
    for k, v in current_params.items():
        print(f"  {k}: {v}")
    
    # Run baseline test
    print("\n" + "="*80)
    print("BASELINE TEST (Current Parameters)")
    print("="*80)
    backtest = Backtest(df, obs)
    backtest.run()
    backtest.report()
    
    if backtest.trades:
        trades_df = pd.DataFrame(backtest.trades)
        analyzer = TradeAnalyzer(trades_df)
        insights = analyzer.analyze_loss_patterns()
        
        print("\n" + "="*80)
        print("TRADE ANALYSIS - ISSUES FOUND")
        print("="*80)
        
        if insights['issues']:
            for i, issue in enumerate(insights['issues'], 1):
                print(f"\n{i}. [{issue['severity']}] {issue['type']}")
                print(f"   Problem: {issue['description']}")
                print(f"   Fix: {issue['recommendation']}")
        else:
            print("No major issues found! Bot is performing well.")
        
        # Get suggestions
        new_params, changes, _ = analyzer.suggest_parameters(current_params)
        
        if changes:
            print("\n" + "="*80)
            print("SUGGESTED PARAMETER CHANGES")
            print("="*80)
            for change in changes:
                print(f"  {change}")
            
            # Run adaptive optimization
            optimizer = AdaptiveOptimizer(df, obs)
            best_result, all_results = optimizer.adaptive_search(current_params, max_iterations=10)
            
            print("\n" + "="*80)
            print("OPTIMIZATION COMPLETE")
            print("="*80)
            print("\nBEST PARAMETERS FOUND:")
            print(f"  Stop Loss: {best_result['SL']}%")
            print(f"  Take Profit: {best_result['TP']}%")
            print(f"  Min Confluence: {int(best_result['Conf'])}")
            print(f"  Min OB Move: {best_result['OB_Move']}%")
            print(f"\nEXPECTED PERFORMANCE:")
            print(f"  Trades: {best_result['Trades']}")
            print(f"  Win Rate: {best_result['Win_Rate']:.1f}%")
            print(f"  Return: {best_result['Return_%']:.2f}%")
            print(f"  Avg Win: ${best_result['Avg_Win']:.2f}")
            print(f"  Avg Loss: ${best_result['Avg_Loss']:.2f}")
            print(f"  Quality Score: {best_result['Quality_Score']:.2f}")
            
            # Save optimal config
            config_code = f"""
# OPTIMIZED PARAMETERS (Generated by intelligent_optimizer.py)
# Based on analysis of {len(trades_df)} trades

STOP_LOSS_PCT = {best_result['SL']}    # Optimized stop-loss
TAKE_PROFIT_PCT = {best_result['TP']}   # Optimized take-profit
CONFLUENCE_MIN = {int(best_result['Conf'])}        # Optimized confluence requirement
MIN_OB_MOVE_PCT = {best_result['OB_Move']}  # Optimized order block move threshold

# Expected Performance:
# - Win Rate: {best_result['Win_Rate']:.1f}%
# - Return: {best_result['Return_%']:.2f}%
# - Trades: {best_result['Trades']}
"""
            
            with open('optimized_config.py', 'w') as f:
                f.write(config_code)
            
            print("\n" + "="*80)
            print("SAVED: optimized_config.py")
            print("To use these parameters, copy them to orderblock_bot.py (lines 20-23)")
            print("="*80)
            
            # Save full results
            results_df = pd.DataFrame(all_results)
            results_df.to_csv('adaptive_optimization_results.csv', index=False)
            print("SAVED: adaptive_optimization_results.csv (all tested combinations)")
            
        else:
            print("\nCurrent parameters are already optimal!")
    
    else:
        print("\nERROR: No trades generated. Parameters may be too restrictive.")
        print("Try lowering CONFLUENCE_MIN or MIN_OB_MOVE_PCT")

if __name__ == "__main__":
    main()
