# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-10-18

### Added
- Initial release of Crypto Order Block Trading Bot
- ICT-style order block detection algorithm
- Multi-indicator confluence system (RSI, divergence, volume, momentum)
- Comprehensive backtesting engine
- Intelligent parameter optimization with trade analysis
- Advanced features module:
  - Market regime detection (trending/ranging/choppy)
  - Machine learning trade quality predictor
  - Dynamic position sizing
  - Multi-timeframe analysis
  - Advanced risk management
- Telegram alert integration
- Live trading connector for Binance (testnet & live)
- Demo data generator for offline testing
- Interactive chart visualization with:
  - Order blocks overlay
  - Trade entry/exit markers
  - RSI indicator panel
  - Equity curve panel
- Configuration system via YAML
- Comprehensive documentation

### Features
- **Strategy**: ICT Order Blocks with 5 confluence factors
- **Risk Management**: Configurable SL/TP, position sizing, daily limits
- **Optimization**: Auto-tuning with 48+ parameter combinations
- **Performance Tracking**: Real-time metrics and reporting
- **Safety Features**: Paper trading, testnet support, risk limits

### Performance (on demo data)
- Win Rate: 42.9% (default) / 45% (optimized)
- Return: +0.12% (default) / +3.29% (optimized)
- Max Drawdown: -1.04%
- Risk/Reward: 1:2 ratio

## [Unreleased]

### Planned Features
- [ ] Web dashboard with Streamlit/Plotly
- [ ] Multiple exchange support (Kraken, Coinbase, etc.)
- [ ] Order book analysis integration
- [ ] Sentiment analysis from social media
- [ ] Portfolio management for multiple pairs
- [ ] Auto-compounding with reinvestment
- [ ] Cloud deployment guide (AWS/GCP/Heroku)
- [ ] Mobile app notifications
- [ ] Advanced ML models (LSTM, transformer)
- [ ] Walk-forward optimization
- [ ] Monte Carlo simulation
- [ ] Discord bot integration

### Known Issues
- Market regime detection needs calibration for crypto volatility
- ML predictor requires 20+ trades for effective training
- Live trading integration not extensively tested (use testnet!)
- Unicode characters in logs may cause issues on Windows terminals

### To Do
- Add more comprehensive unit tests
- Improve documentation with video tutorials
- Create example strategies for different market conditions
- Add support for leverage trading (with warnings)
- Implement trailing stop-loss
- Add breakeven stops after X% profit
