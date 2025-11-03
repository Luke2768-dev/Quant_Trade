
"""
Demo Trading Bot (Backtesting Mode)
Trading bot that backtests strategies using historical data from Binance Vision
Tests against real market data from January 2022 to January 2023
"""

import json
import time
from datetime import datetime
import pandas as pd
import numpy as np
import os

from data_fetcher import BinanceDataFetcher
from strategy import MovingAverageCrossover
from position_manager import PositionManager


class DemoTradingBot:
    """
    Backtesting trading bot using real historical data
    
    Features:
    - Uses real market data from Binance Vision
    - Simulates account balance
    - Executes strategy-based trades
    - Tracks positions and P&L
    - Full logging of all activities
    """
    
    def __init__(self, config_file='config.json'):
        """
        Initialize the backtesting bot
        
        Parameters:
        - config_file: Path to JSON configuration file
        """
        # Load configuration
        print("Loading configuration...")
        with open(config_file, 'r') as f:
            self.config = json.load(f)
        
        # Simulated account balance
        self.balance_usd = 50000.0  # Starting with $50,000
        self.balance_btc = 0.0
        
        # Initialize data fetcher
        print("Setting up data fetcher...")
        self.data_fetcher = BinanceDataFetcher()
        
        # Initialize trading strategy
        print("Initializing trading strategy...")
        self.strategy = MovingAverageCrossover(
            short_window=self.config['strategy']['short_window'],
            long_window=self.config['strategy']['long_window']
        )
        
        # Initialize position manager
        print("Setting up position manager...")
        self.position_manager = PositionManager(
            min_hold_seconds=self.config['trading']['min_hold_seconds']
        )
        
        # Trading state
        self.running = False
        self.historical_data = None
        self.current_index = 0
        self.current_price = 0.0
        self.symbol = self.config['trading']['symbol']
        
        print(f"\nBot initialized for {self.symbol} (BACKTESTING MODE)")
        print(f"Strategy: {self.config['strategy']['name']}")
        print(f"Minimum hold time: {self.config['trading']['min_hold_seconds']} seconds")
        print(f"Position size: {self.config['trading']['position_size_percent']*100}% of balance")
        print(f"\nStarting balance: ${self.balance_usd:.2f}")
    
    def load_historical_data(self, start_date='2022-01-01', end_date='2023-01-01'):
        """
        Load historical data from Binance Vision or local cache
        
        Parameters:
        - start_date: Start date for backtesting
        - end_date: End date for backtesting
        
        Returns:
        - True if successful, False otherwise
        """
        cache_file = 'historical_data_2022.csv'
        
        # Check if we have cached data
        if os.path.exists(cache_file):
            print(f"\nLoading cached historical data from {cache_file}...")
            try:
                self.historical_data = pd.read_csv(cache_file)
                self.historical_data['timestamp'] = pd.to_datetime(self.historical_data['timestamp'])
                print(f"✓ Loaded {len(self.historical_data):,} data points from cache")
                print(f"✓ Date range: {self.historical_data.iloc[0]['timestamp']} to {self.historical_data.iloc[-1]['timestamp']}")
                return True
            except Exception as e:
                print(f"Error loading cache: {e}")
                print("Fetching fresh data...")
        
        # Fetch from Binance Vision
        print("\nFetching historical data from Binance Vision...")
        self.historical_data = self.data_fetcher.fetch_date_range(
            symbol='BTCUSDT',
            interval='1m',
            start_date=start_date,
            end_date=end_date
        )
        
        if self.historical_data is not None:
            # Save to cache
            self.historical_data.to_csv(cache_file, index=False)
            print(f"✓ Data cached to {cache_file}")
            return True
        else:
            print("✗ Failed to load historical data")
            return False
    
    def get_account_balance(self):
        """
        Get simulated account balance
        
        Returns:
        - Balance information
        """
        total_value = self.balance_usd + (self.balance_btc * self.current_price)
        
        return {
            'usd': self.balance_usd,
            'btc': self.balance_btc,
            'total_value': total_value
        }
    
    def get_market_window(self, window_size=100):
        """
        Get a window of historical data for strategy analysis
        
        Parameters:
        - window_size: Number of data points to include
        
        Returns:
        - DataFrame with price data
        """
        if self.historical_data is None or self.current_index < window_size:
            return None
        
        # Get data window ending at current index
        start_idx = max(0, self.current_index - window_size + 1)
        end_idx = self.current_index + 1
        
        df = self.historical_data.iloc[start_idx:end_idx].copy()
        
        # Update current price
        self.current_price = df.iloc[-1]['close']
        
        return df
    
    def calculate_position_size(self):
        """
        Calculate position size based on available balance
        
        Returns:
        - Quantity of BTC to trade
        """
        # Calculate position size based on percentage of balance
        position_value = self.balance_usd * self.config['trading']['position_size_percent']
        
        # Apply maximum position size limit
        max_size = self.config['risk']['max_position_size_usd']
        if position_value > max_size:
            position_value = max_size
        
        # Check minimum trade size
        min_size = self.config['risk']['min_trade_size_usd']
        if position_value < min_size:
            return 0
        
        # Calculate quantity
        quantity = position_value / self.current_price
        
        return quantity
    
    def execute_buy(self):
        """
        Execute a simulated buy order
        
        Returns:
        - True if successful, False otherwise
        """
        # Calculate position size
        quantity = self.calculate_position_size()
        
        if quantity <= 0:
            return False
        
        # Execute trade (simulated)
        cost = quantity * self.current_price
        
        # Update balances
        self.balance_usd -= cost
        self.balance_btc += quantity
        
        # Open position in position manager
        self.position_manager.open_position(
            symbol=self.symbol,
            quantity=quantity,
            entry_price=self.current_price,
            order_id=f"BACKTEST_{self.current_index}"
        )
        
        # Log trade
        self.log_trade('BUY', quantity, self.current_price)
        
        return True
    
    def execute_sell(self):
        """
        Execute a simulated sell order
        
        Returns:
        - True if successful, False otherwise
        """
        # Check if we have a position
        if not self.position_manager.has_position():
            return False
        
        # Get position details
        position = self.position_manager.get_position_info()
        if position is None:
            return False
        
        quantity = position['quantity']
        
        # Execute trade (simulated)
        proceeds = quantity * self.current_price
        
        # Update balances
        self.balance_usd += proceeds
        self.balance_btc -= quantity
        
        # Close position
        self.position_manager.close_position(
            exit_price=self.current_price,
            order_id=f"BACKTEST_{self.current_index}"
        )
        
        # Log trade
        self.log_trade('SELL', quantity, self.current_price)
        
        return True
    
    def log_trade(self, side, quantity, price):
        """
        Log trade to CSV file
        
        Parameters:
        - side: 'BUY' or 'SELL'
        - quantity: Amount traded
        - price: Execution price
        """
        import csv
        
        log_file = 'backtest_log.csv'
        file_exists = os.path.isfile(log_file)
        
        with open(log_file, 'a', newline='') as f:
            writer = csv.writer(f)
            
            if not file_exists:
                writer.writerow(['Timestamp', 'Side', 'Symbol', 'Quantity', 'Price', 'Value', 'Balance_USD', 'Balance_BTC'])
            
            timestamp = self.historical_data.iloc[self.current_index]['timestamp']
            value = quantity * price
            writer.writerow([timestamp, side, self.symbol, quantity, price, value, self.balance_usd, self.balance_btc])
    
    def run_backtest(self, interval_minutes=10):
        """
        Run backtest on historical data
        
        Parameters:
        - interval_minutes: Process data every N minutes (to speed up backtesting)
        """
        if self.historical_data is None:
            print("No historical data loaded!")
            return
        
        print("\n" + "="*60)
        print("STARTING BACKTEST")
        print("="*60)
        
        initial_balance = self.balance_usd
        
        # Start from a point where we have enough data for moving averages
        window_size = self.config['strategy']['data_points']
        self.current_index = window_size
        
        total_points = len(self.historical_data)
        
        print(f"\nBacktest period: {self.historical_data.iloc[0]['timestamp']} to {self.historical_data.iloc[-1]['timestamp']}")
        print(f"Total data points: {total_points:,}")
        print(f"Processing every {interval_minutes} minutes")
        print(f"Starting from index {self.current_index}")
        
        self.running = True
        trades_count = 0
        
        try:
            while self.current_index < total_points:
                # Get market data window
                df = self.get_market_window(window_size)
                
                if df is None:
                    self.current_index += interval_minutes
                    continue
                
                # Check position status
                has_position = self.position_manager.has_position()
                
                if has_position:
                    # Check if we should sell
                    if self.strategy.should_sell(df):
                        if self.execute_sell():
                            trades_count += 1
                            if trades_count % 10 == 0:
                                print(f"Progress: {self.current_index}/{total_points} | Trades: {trades_count} | Balance: ${self.get_account_balance()['total_value']:.2f}")
                else:
                    # Check if we should buy
                    if self.strategy.should_buy(df):
                        if self.execute_buy():
                            trades_count += 1
                            if trades_count % 10 == 0:
                                print(f"Progress: {self.current_index}/{total_points} | Trades: {trades_count} | Balance: ${self.get_account_balance()['total_value']:.2f}")
                
                # Move forward in time
                self.current_index += interval_minutes
                
        except KeyboardInterrupt:
            print("\n\nBacktest interrupted...")
        
        # Print final summary
        print("\n" + "="*60)
        print("BACKTEST COMPLETED")
        print("="*60)
        
        final_balance = self.get_account_balance()
        profit_loss = final_balance['total_value'] - initial_balance
        profit_percent = (profit_loss / initial_balance) * 100
        
        print(f"\nInitial Balance: ${initial_balance:.2f}")
        print(f"Final Balance: ${final_balance['total_value']:.2f}")
        print(f"P&L: ${profit_loss:.2f} ({profit_percent:+.2f}%)")
        print(f"Total Trades: {trades_count}")
        
        self.position_manager.print_summary()


if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║        BACKTESTING BOT - BINANCE HISTORICAL DATA         ║
    ║                                                          ║
    ║  Strategy: Moving Average Crossover (Long Only)         ║
    ║  Period: January 2022 - January 2023                    ║
    ║  Data Source: Binance Vision (Real Market Data)         ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    # Create bot
    bot = DemoTradingBot('config.json')
    
    # Load historical data
    if bot.load_historical_data(start_date='2022-01-01', end_date='2023-01-01'):
        # Run backtest (process every 10 minutes to speed up)
        bot.run_backtest(interval_minutes=10)
    else:
        print("\nFailed to load historical data. Please check your internet connection.")
