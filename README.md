# Quantitative Trading Bot for Roostoo Mock Exchange

A simple quantitative trading algorithm that executes long-only trades on Roostoo Mock Exchange using a moving average crossover strategy.

## Features

- **Long-Only Trading**: Only buys assets, no short selling
- **Minimum Hold Time**: Enforces 1-minute minimum holding period per trade
- **Moving Average Strategy**: Uses simple moving average crossover for signals
- **Risk Management**: Position sizing based on available balance with limits
- **Trade Logging**: All trades logged to CSV file with timestamps
- **Binance Data**: Uses historical data from Binance Vision for analysis

## Components

1. **roostoo_client.py** - API client for Roostoo Mock Exchange with HMAC SHA256 authentication
2. **data_fetcher.py** - Downloads historical price data from Binance Vision
3. **strategy.py** - Moving average crossover trading strategy implementation
4. **position_manager.py** - Manages positions and enforces minimum hold time
5. **trading_bot.py** - Main bot that orchestrates all components
6. **config.json** - Configuration file for API keys and strategy parameters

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

```bash
python trading_bot.py
```

The bot will:
- Connect to Roostoo API
- Check your account balance
- Start monitoring the market every 10 seconds
- Execute trades based on strategy signals
- Print all activity to console
- Log trades to `trade_log.csv`

Press `Ctrl+C` to stop the bot and see trading summary.

## Strategy Details

**Moving Average Crossover (Long Only)**

- **Short MA**: 5-period moving average (fast, responsive)
- **Long MA**: 20-period moving average (slow, smooth)
- **Entry**: Short MA crosses above Long MA
- **Exit**: Short MA crosses below Long MA
- **Minimum Hold**: 1 minute per trade

## Files Generated

- `trade_log.csv` - Log of all executed trades
- Trading performance displayed in console when bot stops

## Notes

- Uses basic Python libraries only (requests, pandas, numpy)
- All code is heavily annotated for learning purposes
- Designed for Roostoo Mock Exchange (paper trading)
- Historical data from Binance Vision is public and free
