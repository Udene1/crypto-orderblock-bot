# Crypto Order Block Trading Bot

An educational trading bot that detects ICT-style Order Blocks (OBs) on crypto markets and generates signals based on technical confluence (RSI, divergence, volume, momentum).

## Features
- **Market**: ETH/USD on 1-hour timeframe (400+ bars)
- **Data Source**: Binance via CCXT (no API key needed for historical data)
- **Strategy**: Order Block detection + multi-indicator confluence
  - RSI (14-period): Oversold/Overbought zones
  - Divergence: Bullish/Bearish price-RSI divergence
  - Volume: Above-average confirmation
  - Momentum: Higher Highs/Higher Lows pattern
- **Backtest Engine**: Simulates trades, calculates PnL, win rate, max drawdown
- **Risk Management**: Stop-loss (%), take-profit (%), position sizing
- **Visualization**: Price chart with OBs, signals, RSI, equity curve

## Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Run backtest
python orderblock_bot.py
```

## Configuration
Edit `orderblock_bot.py` to customize:
- `SYMBOL`: Trading pair (default: "ETH/USDT")
- `TIMEFRAME`: Candle interval (default: "1h")
- `BARS`: Number of historical bars (default: 450)
- `STOP_LOSS_PCT`: Stop-loss percentage (default: 2%)
- `TAKE_PROFIT_PCT`: Take-profit percentage (default: 4%)
- `POSITION_SIZE`: Trade size in USD (default: 1000)

## Output
- Console: Trade log, performance metrics (win rate, total PnL, max drawdown)
- Chart: Price with OBs + signals, RSI, equity curve

## Disclaimer
⚠️ **Educational purposes only**. Trading involves substantial risk. Backtest thoroughly, paper trade first, and never risk capital you cannot afford to lose. This is not financial advice.

## Next Steps
- Optimize parameters via grid search
- Add multi-timeframe analysis (4h confirmation)
- Integrate live alerts (Telegram/Discord)
- Connect to Binance API for live trading (at your own risk)
