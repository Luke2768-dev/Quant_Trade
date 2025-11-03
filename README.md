# Quantitative Trading Bot for Roostoo Mock Exchange

A simple quantitative trading algorithm that executes long-only trades using a moving average crossover strategy. Includes both full API integration and a demo simulation mode.

## Features

- **Long-Only Trading**: Only buys assets, no short selling
- **Minimum Hold Time**: Enforces 1-minute minimum holding period per trade
- **Moving Average Strategy**: Uses simple moving average crossover for signals
- **Risk Management**: Position sizing based on available balance with limits
- **Trade Logging**: All trades logged to CSV file with timestamps
- **Demo Mode**: Fully functional simulation without requiring API access
- **Basic Libraries Only**: Uses only requests, pandas, and numpy

## Components

1. **roostoo_client.py** - API client for Roostoo Mock Exchange with HMAC SHA256 authentication
2. **data_fetcher.py** - Downloads historical price data from Binance Vision
3. **simple_data_generator.py** - Generates synthetic price data for simulation
4. **strategy.py** - Moving average crossover trading strategy implementation
5. **position_manager.py** - Manages positions and enforces minimum hold time
6. **trading_bot.py** - Main bot with full Roostoo API integration
7. **demo_mode_bot.py** - Simulation bot (recommended for testing)
8. **config.json** - Configuration file for API keys and strategy parameters

## Configuration

Edit `config.json` to customize:

- API credentials (already configured)
- Trading symbol (default: BTC/USDT)
- Moving average windows (short: 5, long: 20)
- Position size percentage (default: 10% of balance)
- Minimum hold time (default: 60 seconds)
- Risk limits (max position size, min trade size)

## How It Works

1. **Data Collection**: Fetches recent 1-minute price data from Binance Vision
2. **Signal Generation**: Calculates short and long moving averages
   - BUY when short MA crosses above long MA (bullish)
   - SELL when short MA crosses below long MA (bearish)
3. **Order Execution**: Places market orders on Roostoo Mock Exchange
4. **Position Management**: Tracks open positions and enforces 1-minute minimum hold
5. **Logging**: Records all trades with timestamps, prices, and P&L

## Running the Bot

### Demo Mode (Recommended)

**This is the primary mode for this implementation** as it provides a fully functional trading simulation.

```bash
python demo_mode_bot.py
```

The demo bot will:
- Simulate a $50,000 trading account
- Generate realistic price movements
- Execute strategy-based trades
- Track all positions and P&L
- Run for 20 cycles then automatically stop
- Log trades to `trade_log_demo.csv`

This is perfect for learning and testing the strategy without API access!

### Live Mode (Experimental - Roostoo API Integration)

```bash
python trading_bot.py
```

This version includes full Roostoo API integration but:
- Roostoo API may have regional access restrictions
- Uses synthetic data for strategy signals (due to Binance Vision data availability)
- Provides real API connectivity examples for learning

**For actual trading**: The demo mode is recommended as it provides the same strategy logic in a controlled environment.

## Strategy Details

**Moving Average Crossover (Long Only)**

- **Short MA**: 5-period moving average (fast, responsive)
- **Long MA**: 20-period moving average (slow, smooth)
- **Entry**: Short MA crosses above Long MA
- **Exit**: Short MA crosses below Long MA
- **Minimum Hold**: 1 minute per trade

## Files Generated

- `trade_log_demo.csv` - Log of trades from demo mode
- `trade_log.csv` - Log of trades from live mode
- Trading performance displayed in console when bot stops

## Code Annotations

All code files include extensive comments explaining:
- What each function does
- How the algorithms work
- The purpose of each calculation
- Step-by-step logic for complex operations

Perfect for learning quantitative trading concepts!

## Notes

- Uses only basic Python libraries (requests, pandas, numpy)
- All code is heavily annotated for learning purposes
- Demo mode allows testing without API access
- Minimum hold time prevents rapid trading
- Position sizing includes risk limits
