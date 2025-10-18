"""
Live Trading Integration
Connect to Binance for real-time trading (USE AT YOUR OWN RISK!)
"""

import ccxt
import time
from datetime import datetime

class LiveTradingConnector:
    """
    DANGER: This connects to real exchanges with real money!
    
    Before using:
    1. Test EXTENSIVELY on paper trading
    2. Start with TINY amounts
    3. Set strict risk limits
    4. Monitor constantly
    5. Understand you can lose money
    """
    
    def __init__(self, exchange_name='binance', api_key=None, api_secret=None, testnet=True):
        """
        Initialize exchange connection
        
        Args:
            exchange_name: 'binance', 'kraken', etc.
            api_key: Your API key
            api_secret: Your API secret
            testnet: If True, use testnet (paper trading)
        """
        self.exchange_name = exchange_name
        self.testnet = testnet
        
        if testnet:
            print("⚠️ TESTNET MODE - Using paper trading")
            exchange_class = getattr(ccxt, exchange_name)
            self.exchange = exchange_class({
                'apiKey': api_key,
                'secret': api_secret,
                'enableRateLimit': True,
                'options': {
                    'defaultType': 'future',
                    'testnet': True,
                }
            })
        else:
            print("🚨 LIVE MODE - REAL MONEY AT RISK!")
            exchange_class = getattr(ccxt, exchange_name)
            self.exchange = exchange_class({
                'apiKey': api_key,
                'secret': api_secret,
                'enableRateLimit': True,
            })
        
        self.open_orders = {}
    
    def get_balance(self):
        """Get account balance"""
        try:
            balance = self.exchange.fetch_balance()
            return balance
        except Exception as e:
            print(f"Error fetching balance: {e}")
            return None
    
    def place_market_order(self, symbol, side, amount_usd):
        """
        Place market order
        
        Args:
            symbol: 'ETH/USDT'
            side: 'buy' or 'sell'
            amount_usd: Dollar amount to trade
        
        Returns:
            Order object or None
        """
        try:
            # Get current price
            ticker = self.exchange.fetch_ticker(symbol)
            current_price = ticker['last']
            
            # Calculate amount in base currency
            amount = amount_usd / current_price
            
            # Place order
            order = self.exchange.create_market_order(
                symbol=symbol,
                side=side,
                amount=amount
            )
            
            print(f"✅ Order placed: {side.upper()} {amount:.4f} {symbol} @ ~${current_price:.2f}")
            return order
            
        except Exception as e:
            print(f"❌ Order failed: {e}")
            return None
    
    def place_limit_order(self, symbol, side, amount, price):
        """Place limit order at specific price"""
        try:
            order = self.exchange.create_limit_order(
                symbol=symbol,
                side=side,
                amount=amount,
                price=price
            )
            print(f"✅ Limit order placed: {side.upper()} {amount:.4f} @ ${price:.2f}")
            return order
        except Exception as e:
            print(f"❌ Limit order failed: {e}")
            return None
    
    def set_stop_loss(self, symbol, side, amount, stop_price):
        """Set stop-loss order"""
        try:
            # For Binance futures
            order = self.exchange.create_order(
                symbol=symbol,
                type='STOP_MARKET',
                side='sell' if side == 'buy' else 'buy',
                amount=amount,
                params={'stopPrice': stop_price}
            )
            print(f"✅ Stop-loss set @ ${stop_price:.2f}")
            return order
        except Exception as e:
            print(f"❌ Stop-loss failed: {e}")
            return None
    
    def set_take_profit(self, symbol, side, amount, take_profit_price):
        """Set take-profit order"""
        try:
            order = self.exchange.create_order(
                symbol=symbol,
                type='TAKE_PROFIT_MARKET',
                side='sell' if side == 'buy' else 'buy',
                amount=amount,
                params={'stopPrice': take_profit_price}
            )
            print(f"✅ Take-profit set @ ${take_profit_price:.2f}")
            return order
        except Exception as e:
            print(f"❌ Take-profit failed: {e}")
            return None
    
    def cancel_order(self, order_id, symbol):
        """Cancel open order"""
        try:
            self.exchange.cancel_order(order_id, symbol)
            print(f"✅ Order {order_id} cancelled")
            return True
        except Exception as e:
            print(f"❌ Cancel failed: {e}")
            return False
    
    def get_open_positions(self):
        """Get all open positions"""
        try:
            positions = self.exchange.fetch_positions()
            return [p for p in positions if float(p['contracts']) > 0]
        except Exception as e:
            print(f"Error fetching positions: {e}")
            return []
    
    def close_position(self, symbol):
        """Close entire position for symbol"""
        try:
            positions = self.get_open_positions()
            for pos in positions:
                if pos['symbol'] == symbol:
                    amount = abs(float(pos['contracts']))
                    side = 'sell' if pos['side'] == 'long' else 'buy'
                    order = self.place_market_order(symbol, side, amount * float(pos['markPrice']))
                    print(f"✅ Position closed: {symbol}")
                    return order
            print(f"No open position for {symbol}")
            return None
        except Exception as e:
            print(f"❌ Close position failed: {e}")
            return None

# ==================== SAFETY CHECKLIST ====================
def print_safety_checklist():
    """Print safety checklist before live trading"""
    print("""
╔════════════════════════════════════════════════════════════╗
║              LIVE TRADING SAFETY CHECKLIST                  ║
╚════════════════════════════════════════════════════════════╝

BEFORE YOU ENABLE LIVE TRADING, VERIFY:

✅ 1. Backtested on 6+ months of data
✅ 2. Paper traded for 2-4 weeks successfully
✅ 3. Understand risk management completely
✅ 4. Set max loss limits (daily, weekly, monthly)
✅ 5. Starting with TINY position sizes
✅ 6. API keys have IP restrictions enabled
✅ 7. API keys have withdrawal disabled
✅ 8. Using testnet first
✅ 9. Monitoring system is in place
✅ 10. Emergency stop procedure defined
✅ 11. Only risking money you can afford to lose
✅ 12. Emotionally prepared for losses

RECOMMENDED FIRST TRADE SETTINGS:
  • Position size: $10-$50 maximum
  • Stop-loss: 2%
  • Take-profit: 4%
  • Max daily trades: 3
  • Max daily loss: $20

⚠️ NEVER:
  ❌ Trade with borrowed money
  ❌ Risk more than 1-2% per trade
  ❌ Trade when emotional
  ❌ Change strategy mid-trade
  ❌ Override stop-losses
  ❌ Ignore risk limits

═══════════════════════════════════════════════════════════

Type 'I UNDERSTAND THE RISKS' to continue...
""")

# ==================== EXAMPLE USAGE ====================
if __name__ == "__main__":
    print_safety_checklist()
    
    print("\n" + "="*60)
    print("EXAMPLE: Setting up live trading (testnet)")
    print("="*60 + "\n")
    
    # Example with testnet (paper trading)
    connector = LiveTradingConnector(
        exchange_name='binance',
        api_key='YOUR_TESTNET_API_KEY',  # Get from testnet.binance.vision
        api_secret='YOUR_TESTNET_SECRET',
        testnet=True  # Always start with testnet!
    )
    
    print("\nExample commands:")
    print("1. connector.get_balance()")
    print("2. connector.place_market_order('ETH/USDT', 'buy', 100)")
    print("3. connector.set_stop_loss('ETH/USDT', 'buy', 0.04, 2450)")
    print("4. connector.set_take_profit('ETH/USDT', 'buy', 0.04, 2600)")
    print("5. connector.close_position('ETH/USDT')")
    
    print("\n⚠️ To use real money, set testnet=False (NOT RECOMMENDED for beginners!)")
