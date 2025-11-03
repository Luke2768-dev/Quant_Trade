# Quantitative Trading Bot - Project Documentation

## Overview
A quantitative trading algorithm that executes long-only trades with minimum 1-minute holding periods using a moving average crossover strategy. Includes both Roostoo API integration and a standalone demo simulation mode.

## Project Structure
```
.
├── demo_mode_bot.py        # Demo simulation bot (PRIMARY - recommended)
├── trading_bot.py          # Live bot with Roostoo API integration
├── roostoo_client.py       # Roostoo API client with HMAC SHA256 auth
├── data_fetcher.py         # Binance Vision data fetcher
├── simple_data_generator.py # Synthetic price data generator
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

### Primary Mode (Recommended):
Execute: `python demo_mode_bot.py`

This runs a complete simulation with:
- $50,000 virtual account
- Realistic price movements
- Full strategy execution
- Position tracking and P&L
- Automatic 20-cycle run

### Alternative (API Integration):
Execute: `python trading_bot.py`

Requires Roostoo API access (may have regional restrictions).

## Recent Changes
- 2025-11-03: Initial project setup with all core components
- Implemented demo simulation mode (primary/recommended)
- Created Roostoo API client with HMAC SHA256 authentication
- Built moving average crossover strategy with full annotations
- Added position manager with 1-minute hold enforcement
- All modules include extensive code comments for learning

## Implementation Notes
- Demo mode is the primary implementation due to:
  - No API access restrictions
  - Fully controlled testing environment
  - Same strategy logic as live mode
- Live mode provides API integration examples but may have regional access limitations
- All code uses basic libraries only (requests, pandas, numpy) as requested
- Extensive annotations throughout for educational purposes
