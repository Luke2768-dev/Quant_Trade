# Quantitative Trading Bot - Project Documentation

## Overview
A quantitative trading algorithm for Roostoo Mock Exchange that executes long-only trades with minimum 1-minute holding periods using a moving average crossover strategy.

## Project Structure
```
.
├── trading_bot.py          # Main bot orchestrator
├── roostoo_client.py       # Roostoo API client with HMAC SHA256 auth
├── data_fetcher.py         # Binance Vision data fetcher
├── strategy.py             # Moving average crossover strategy
├── position_manager.py     # Position tracking and hold time enforcement
├── config.json            # Configuration (API keys, strategy params)
├── README.md              # Project documentation
└── .gitignore            # Git ignore rules
```

## Key Features
- Long-only trading (no short selling)
- 1-minute minimum hold time per trade
- Moving average crossover signals (5/20 period)
- Roostoo Mock Exchange integration
- Historical data from Binance Vision
- Trade logging to CSV

## API Credentials
- Roostoo API Key: Configured in config.json
- Roostoo API Secret: Configured in config.json
- Base URL: https://mock-api.roostoo.com

## Strategy Configuration
- Symbol: BTC/USDT
- Short MA: 5 periods
- Long MA: 20 periods
- Position Size: 10% of available balance
- Max Position: $5,000
- Min Trade: $10
- Check Interval: 10 seconds

## Running the Bot
Execute: `python trading_bot.py`

The bot will continuously monitor the market and execute trades based on the strategy.

## Recent Changes
- 2025-11-03: Initial project setup with all core components
- All modules implemented with detailed annotations
- Configuration file created with API credentials
