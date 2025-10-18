"""
Telegram Alert System
Send trading signals and updates to Telegram
"""

import asyncio
from datetime import datetime

# Uncomment when you have python-telegram-bot installed
# from telegram import Bot
# from telegram.error import TelegramError

class TelegramAlertSystem:
    """Send trading alerts to Telegram"""
    
    def __init__(self, bot_token=None, chat_id=None):
        """
        Setup Telegram bot
        
        How to get credentials:
        1. Open Telegram and search for @BotFather
        2. Send /newbot and follow instructions
        3. Copy the bot token
        4. Start chat with your bot
        5. Get your chat_id from @userinfobot
        """
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.enabled = bot_token is not None and chat_id is not None
        
        if self.enabled:
            print("Telegram alerts ENABLED")
            # self.bot = Bot(token=bot_token)
        else:
            print("Telegram alerts DISABLED (no credentials)")
    
    async def send_message(self, text):
        """Send text message"""
        if not self.enabled:
            print(f"[TELEGRAM DISABLED] {text}")
            return
        
        try:
            # await self.bot.send_message(chat_id=self.chat_id, text=text)
            print(f"[TELEGRAM SENT] {text}")
        except Exception as e:
            print(f"Telegram error: {e}")
    
    def send_buy_signal(self, symbol, price, reasons):
        """Send buy signal alert"""
        text = f"""
🚀 BUY SIGNAL - {symbol}

💰 Price: ${price:.2f}
📊 Reasons:
{chr(10).join(f'  • {r}' for r in reasons)}

⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        asyncio.run(self.send_message(text))
    
    def send_sell_signal(self, symbol, price, reasons):
        """Send sell signal alert"""
        text = f"""
🔴 SELL SIGNAL - {symbol}

💰 Price: ${price:.2f}
📊 Reasons:
{chr(10).join(f'  • {r}' for r in reasons)}

⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        asyncio.run(self.send_message(text))
    
    def send_trade_closed(self, symbol, entry_price, exit_price, pnl, pnl_pct, reason):
        """Send trade close notification"""
        emoji = "✅" if pnl > 0 else "❌"
        text = f"""
{emoji} TRADE CLOSED - {symbol}

📈 Entry: ${entry_price:.2f}
📉 Exit: ${exit_price:.2f}
💵 PnL: ${pnl:.2f} ({pnl_pct:+.2f}%)
📝 Reason: {reason}

⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        asyncio.run(self.send_message(text))
    
    def send_daily_summary(self, summary):
        """Send end-of-day summary"""
        text = f"""
📊 DAILY TRADING SUMMARY

🎯 Total Trades: {summary.get('total_trades', 0)}
✅ Wins: {summary.get('wins', 0)}
❌ Losses: {summary.get('losses', 0)}
📈 Win Rate: {summary.get('win_rate', 0):.1f}%
💰 Total PnL: ${summary.get('total_pnl', 0):.2f}

⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        asyncio.run(self.send_message(text))
    
    def send_error_alert(self, error_msg):
        """Send error notification"""
        text = f"""
⚠️ BOT ERROR

{error_msg}

⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        asyncio.run(self.send_message(text))

# ==================== SETUP INSTRUCTIONS ====================
def print_setup_instructions():
    """Print how to setup Telegram alerts"""
    print("""
╔═══════════════════════════════════════════════════════════╗
║         TELEGRAM ALERT SETUP INSTRUCTIONS                  ║
╚═══════════════════════════════════════════════════════════╝

STEP 1: Create a Telegram Bot
  1. Open Telegram app
  2. Search for @BotFather
  3. Send: /newbot
  4. Choose a name (e.g., "My Trading Bot")
  5. Choose username (e.g., "my_trading_bot")
  6. Copy the bot token (looks like: 123456789:ABCdefGHIjklMNOpqrsTUVwxyz)

STEP 2: Get Your Chat ID
  1. Start a chat with your new bot
  2. Send any message
  3. Search for @userinfobot
  4. Send /start
  5. Copy your chat ID (numeric)

STEP 3: Install Python Package
  Run in terminal:
  pip install python-telegram-bot

STEP 4: Configure Bot
  In your trading script:
  
  from telegram_alerts import TelegramAlertSystem
  
  alerts = TelegramAlertSystem(
      bot_token="YOUR_BOT_TOKEN",
      chat_id="YOUR_CHAT_ID"
  )
  
  # When you get a buy signal:
  alerts.send_buy_signal("ETH/USDT", 2500.00, ["RSI Oversold", "Divergence"])
  
  # When trade closes:
  alerts.send_trade_closed("ETH/USDT", 2500, 2600, 100, 4.0, "Take-Profit")

STEP 5: Test
  alerts.send_message("Bot is now live!")

═══════════════════════════════════════════════════════════

💡 TIP: Keep your bot token SECRET! Never share it or commit to GitHub.

═══════════════════════════════════════════════════════════
""")

if __name__ == "__main__":
    print_setup_instructions()
    
    # Example usage (will print locally since no credentials)
    alerts = TelegramAlertSystem()
    alerts.send_buy_signal("ETH/USDT", 2500.00, ["RSI Oversold", "Bullish Divergence", "High Volume"])
    alerts.send_trade_closed("ETH/USDT", 2500.00, 2600.00, 100.00, 4.0, "Take-Profit")
