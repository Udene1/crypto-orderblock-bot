"""
🚀 MASTER CONTROL PANEL 🚀
Central hub for all trading bot features
"""

import os
import sys
from datetime import datetime

def print_header():
    """Print fancy header"""
    print("\n" + "="*70)
    print("  🤖 CRYPTO ORDER BLOCK TRADING BOT - MASTER CONTROL PANEL 🤖")
    print("="*70)
    print(f"  📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  📂 Directory: {os.getcwd()}")
    print("="*70 + "\n")

def print_menu():
    """Print main menu"""
    print("╔═══════════════════════════════════════════════════════════════════╗")
    print("║                        MAIN MENU                                   ║")
    print("╠═══════════════════════════════════════════════════════════════════╣")
    print("║                                                                    ║")
    print("║  📊 BACKTESTING & ANALYSIS                                        ║")
    print("║  ─────────────────────────                                        ║")
    print("║   1. Run Basic Backtest (default settings)                        ║")
    print("║   2. Run Optimized Backtest (best parameters)                     ║")
    print("║   3. Run Parameter Optimization (48 tests)                        ║")
    print("║   4. Run Intelligent Optimizer (AI-powered)                       ║")
    print("║   5. View Previous Results                                        ║")
    print("║                                                                    ║")
    print("║  🔧 ADVANCED FEATURES                                             ║")
    print("║  ───────────────────                                              ║")
    print("║   6. Market Regime Detector Demo                                  ║")
    print("║   7. Machine Learning Predictor Demo                              ║")
    print("║   8. Interactive Dashboard                                        ║")
    print("║   9. Telegram Alerts Setup                                        ║")
    print("║                                                                    ║")
    print("║  💰 LIVE TRADING (⚠️ USE AT YOUR OWN RISK!)                       ║")
    print("║  ────────────────────────────────────                             ║")
    print("║  10. Live Trading Setup Guide                                     ║")
    print("║  11. Test Binance Connection                                      ║")
    print("║  12. Paper Trading Mode (Testnet)                                 ║")
    print("║                                                                    ║")
    print("║  📚 HELP & INFO                                                   ║")
    print("║  ─────────────                                                    ║")
    print("║  13. View Feature Guide                                           ║")
    print("║  14. Quick Start Tutorial                                         ║")
    print("║  15. Check System Status                                          ║")
    print("║                                                                    ║")
    print("║   0. Exit                                                         ║")
    print("║                                                                    ║")
    print("╚═══════════════════════════════════════════════════════════════════╝\n")

def run_basic_backtest():
    """Run default backtest"""
    print("\n🔄 Running basic backtest with default settings...")
    print("   Settings: SL=2%, TP=4%, Confluence=3\n")
    os.system("python orderblock_bot.py")

def run_optimized_backtest():
    """Run with optimized parameters"""
    print("\n🔄 Running optimized backtest...")
    print("   Settings: SL=4%, TP=6%, Confluence=3 (from optimization)\n")
    os.system("python orderblock_bot_optimized.py")

def run_optimization():
    """Run parameter optimization"""
    print("\n🔄 Running parameter optimization (may take 1-2 minutes)...")
    print("   Testing 48 combinations of SL/TP/Confluence...\n")
    os.system("python optimize.py")

def run_intelligent_optimizer():
    """Run AI-powered optimizer"""
    print("\n🤖 Running intelligent optimizer...")
    print("   Analyzing trades and auto-tuning parameters...\n")
    os.system("python intelligent_optimizer.py")

def view_results():
    """View optimization results"""
    print("\n📊 Latest Optimization Results:\n")
    try:
        import pandas as pd
        df = pd.read_csv('optimization_results.csv')
        print(df.head(10).to_string(index=False))
        print(f"\n✓ Full results in: optimization_results.csv")
    except FileNotFoundError:
        print("❌ No results found. Run optimization first (option 3 or 4)")

def market_regime_demo():
    """Demo market regime detection"""
    print("\n🌊 Market Regime Detection Demo\n")
    print("Running demo...")
    code = """
from advanced_features import MarketRegimeDetector
from orderblock_bot import fetch_crypto_data, calculate_rsi

df = fetch_crypto_data()
df['RSI'] = calculate_rsi(df['Close'])
detector = MarketRegimeDetector(df)

print("\\nAnalyzing market regimes for last 10 bars:\\n")
for i in range(len(df)-10, len(df)):
    regime = detector.detect_regime(i)
    time = df.index[i]
    price = df['Close'].iloc[i]
    print(f"{time}: ${price:.2f} - {regime}")
    
print("\\n✓ Market regime affects strategy! Trade only in favorable conditions.")
"""
    exec(code)

def ml_predictor_demo():
    """Demo ML predictor"""
    print("\n🤖 Machine Learning Predictor Demo\n")
    print("""
The ML model predicts trade success probability based on:
- Price position (near high/low)
- RSI deviation from 50
- Divergence presence
- Volume ratio
- Volatility
- Distance from moving averages

Example output:
  Trade 1: 75% confidence → Take (high probability)
  Trade 2: 35% confidence → Skip (low probability)
  Trade 3: 60% confidence → Reduce size (medium)

To enable: Train model with 100+ historical trades
Then use confidence scores for position sizing!
""")

def interactive_dashboard():
    """Launch interactive dashboard"""
    print("\n📊 Launching interactive dashboard...\n")
    os.system("python dashboard.py")

def telegram_setup():
    """Telegram setup guide"""
    print("\n📱 Telegram Alerts Setup\n")
    os.system("python telegram_alerts.py")

def live_trading_guide():
    """Show live trading setup"""
    print("\n⚠️ LIVE TRADING SETUP GUIDE\n")
    os.system("python live_trading_integration.py")

def test_binance():
    """Test Binance connection"""
    print("\n🔌 Testing Binance connection...\n")
    code = """
import ccxt
try:
    exchange = ccxt.binance({'enableRateLimit': True})
    ticker = exchange.fetch_ticker('ETH/USDT')
    print(f"✓ Connected! Current ETH/USDT price: ${ticker['last']:.2f}")
    print(f"  24h High: ${ticker['high']:.2f}")
    print(f"  24h Low: ${ticker['low']:.2f}")
    print(f"  24h Volume: {ticker['baseVolume']:,.0f} ETH")
except Exception as e:
    print(f"❌ Connection failed: {e}")
    print("\\nCheck your internet connection or try offline mode (demo data)")
"""
    exec(code)

def paper_trading():
    """Paper trading info"""
    print("\n📝 Paper Trading Mode\n")
    print("""
Paper trading = simulated real-time trading with fake money

Steps:
1. Get Binance Testnet account (testnet.binance.vision)
2. Generate API keys
3. Configure live_trading_integration.py with testnet=True
4. Run bot in real-time with streaming data
5. Track performance like real trading

Benefits:
✓ Test in real market conditions
✓ No risk of losing money
✓ Validate strategy before going live
✓ Practice execution & monitoring

Recommended: Paper trade for 2-4 weeks before live!
""")

def view_feature_guide():
    """Open feature guide"""
    print("\n📚 Opening Feature Guide...\n")
    guide_path = 'FEATURE_GUIDE.md'
    if os.path.exists(guide_path):
        with open(guide_path, 'r', encoding='utf-8') as f:
            print(f.read())
    else:
        print("❌ FEATURE_GUIDE.md not found")

def quick_start():
    """Quick start tutorial"""
    print("\n🚀 QUICK START TUTORIAL\n")
    print("""
═══════════════════════════════════════════════════════════

STEP 1: Run Your First Backtest
  Command: Option 1 from main menu
  Time: ~10 seconds
  Output: Chart with trades, performance metrics

STEP 2: Review Results
  Look for:
    • Win rate (target: 40-60%)
    • Total PnL (positive = good!)
    • Max drawdown (lower = safer)
    • Number of trades (need 10+ for confidence)

STEP 3: Optimize Parameters
  Command: Option 3 or 4
  Time: 1-2 minutes
  Output: Best SL/TP settings

STEP 4: Apply Optimal Settings
  Edit orderblock_bot.py lines 20-21:
    STOP_LOSS_PCT = [optimized value]
    TAKE_PROFIT_PCT = [optimized value]

STEP 5: Test Different Markets
  Edit line 11: SYMBOL = "BTC/USDT"
  Try: ETH, BTC, SOL, AVAX, MATIC

STEP 6: Enable Advanced Features
  • Telegram alerts (option 9)
  • Dashboard monitoring (option 8)
  • Paper trading (option 12)

═══════════════════════════════════════════════════════════

💡 TIP: Start simple, add features gradually!

═══════════════════════════════════════════════════════════
""")

def check_status():
    """Check system status"""
    print("\n🔍 SYSTEM STATUS CHECK\n")
    print("="*60)
    
    # Check files
    required_files = [
        'orderblock_bot.py',
        'sample_eth_data.csv',
        'requirements.txt',
        'advanced_features.py',
    ]
    
    print("📁 File Check:")
    for file in required_files:
        status = "✓" if os.path.exists(file) else "❌"
        print(f"  {status} {file}")
    
    # Check packages
    print("\n📦 Package Check:")
    packages = ['pandas', 'numpy', 'matplotlib', 'scipy', 'ccxt']
    for pkg in packages:
        try:
            __import__(pkg)
            print(f"  ✓ {pkg}")
        except ImportError:
            print(f"  ❌ {pkg} (run: pip install {pkg})")
    
    # Check data
    print("\n💾 Data Check:")
    if os.path.exists('sample_eth_data.csv'):
        import pandas as pd
        df = pd.read_csv('sample_eth_data.csv')
        print(f"  ✓ Sample data: {len(df)} bars")
    else:
        print("  ❌ No sample data (run: python generate_sample_data.py)")
    
    # Check optimization results
    print("\n📊 Results Check:")
    if os.path.exists('optimization_results.csv'):
        print("  ✓ Optimization results available")
    else:
        print("  ⚠ No optimization results yet")
    
    print("\n" + "="*60)
    print("Status: ", end="")
    if all(os.path.exists(f) for f in required_files):
        print("✅ READY TO TRADE (Demo Mode)")
    else:
        print("⚠️ SETUP INCOMPLETE - Check missing files above")
    print("="*60)

def main():
    """Main control loop"""
    while True:
        print_header()
        print_menu()
        
        try:
            choice = input("Enter your choice (0-15): ").strip()
            
            if choice == '0':
                print("\n👋 Goodbye! Happy trading!\n")
                sys.exit(0)
            
            elif choice == '1':
                run_basic_backtest()
            elif choice == '2':
                run_optimized_backtest()
            elif choice == '3':
                run_optimization()
            elif choice == '4':
                run_intelligent_optimizer()
            elif choice == '5':
                view_results()
            elif choice == '6':
                market_regime_demo()
            elif choice == '7':
                ml_predictor_demo()
            elif choice == '8':
                interactive_dashboard()
            elif choice == '9':
                telegram_setup()
            elif choice == '10':
                live_trading_guide()
            elif choice == '11':
                test_binance()
            elif choice == '12':
                paper_trading()
            elif choice == '13':
                view_feature_guide()
            elif choice == '14':
                quick_start()
            elif choice == '15':
                check_status()
            else:
                print("\n❌ Invalid choice. Please enter a number from 0-15.\n")
            
            input("\nPress Enter to continue...")
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye! Happy trading!\n")
            sys.exit(0)
        except Exception as e:
            print(f"\n❌ Error: {e}\n")
            input("Press Enter to continue...")

if __name__ == "__main__":
    main()
