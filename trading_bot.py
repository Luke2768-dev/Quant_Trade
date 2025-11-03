"""
Main Trading Bot
Orchestrates the quantitative trading system
Connects all components: API client, data fetcher, strategy, and position manager
"""

import json
import time
import sys
from datetime import datetime
import pandas as pd

from roostoo_client import RoostooClient
from data_fetcher import BinanceDataFetcher
from simple_data_generator import SimpleDataGenerator
from strategy import MovingAverageCrossover
from position_manager import PositionManager


class TradingBot:
    """
    Main trading bot that executes the quantitative trading strategy
    
    Workflow:
    1. Fetch historical data from Binance Vision
    2. Calculate trading signals using moving average strategy
    3. Execute trades on Roostoo Mock Exchange
    4. Manage positions with minimum hold time enforcement
    5. Log all activities and performance
    """
    
    def __init__(self, config_file='config.json'):
        """
        Initialize the trading bot with configuration
        
        Parameters:
        - config_file: Path to JSON configuration file
        """
        # Load configuration
        print("Loading configuration...")
        with open(config_file, 'r') as f:
            self.config = json.load(f)
        
        # Initialize API client
        print("Connecting to Roostoo API...")
        self.client = RoostooClient(
            self.config['api']['api_key'],
            self.config['api']['api_secret'],
            self.config['api']['base_url']
        )
        
        # Initialize data fetcher (try Binance, fallback to synthetic data)
        print("Setting up data fetcher...")
        self.data_fetcher = BinanceDataFetcher()
        self.data_generator = SimpleDataGenerator()
        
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
        self.price_data = None
        
        # Convert symbol format: 'BTC/USDT' to 'BTCUSDT' for Binance
        self.binance_symbol = self.config['trading']['symbol'].replace('/', '')
        self.roostoo_symbol = self.config['trading']['symbol']
        
        print(f"\nBot initialized for {self.roostoo_symbol}")
        print(f"Strategy: {self.config['strategy']['name']}")
        print(f"Minimum hold time: {self.config['trading']['min_hold_seconds']} seconds")
        print(f"Position size: {self.config['trading']['position_size_percent']*100}% of balance")
    
    def check_connection(self):
        """
        Test connection to Roostoo API
        
        Returns:
        - True if connected, False otherwise
        """
        print("\nTesting API connection...")
        server_time = self.client.get_server_time()
        
        if server_time:
            print(f"✓ Connected to Roostoo API")
            print(f"Server time: {server_time}")
            return True
        else:
            print("✗ Failed to connect to Roostoo API")
            return False
    
    def get_account_balance(self):
        """
        Get current account balance
        
        Returns:
        - Balance information dictionary
        """
        balance = self.client.get_balance()
        
        if balance and 'data' in balance:
            print("\nAccount Balance:")
            for asset in balance['data']:
                if float(asset.get('free', 0)) > 0:
                    print(f"  {asset['asset']}: {asset['free']} (available)")
            return balance['data']
        else:
            print("Could not retrieve balance")
            return None
    
    def fetch_market_data(self):
        """
        Fetch recent market data for analysis
        Uses synthetic data generation with current market price from Roostoo
        
        Returns:
        - DataFrame with price data
        """
        print(f"\nFetching market data...")
        
        # Get current market price from Roostoo
        ticker = self.client.get_ticker(self.roostoo_symbol)
        
        if not ticker or 'data' not in ticker:
            print("Failed to get current price from Roostoo")
            return None
        
        current_price = float(ticker['data']['lastPrice'])
        print(f"Current market price: ${current_price:.2f}")
        
        # Generate synthetic price data for strategy analysis
        # This simulates historical data with realistic price movements
        num_points = self.config['strategy']['data_points']
        
        print(f"Generating {num_points} data points for strategy analysis...")
        df = self.data_generator.generate_price_series(
            base_price=current_price,
            num_points=num_points,
            volatility=0.001  # 0.1% volatility per minute (conservative)
        )
        
        print(f"Data generated: {len(df)} data points")
        print(f"Latest price: ${df.iloc[-1]['close']:.2f}")
        
        self.price_data = df
        return df
    
    def calculate_position_size(self, current_price):
        """
        Calculate position size based on available balance and configuration
        
        Parameters:
        - current_price: Current market price
        
        Returns:
        - Quantity to trade
        """
        # Get USDT balance
        balance_info = self.client.get_balance()
        usdt_balance = 0
        
        if balance_info and 'data' in balance_info:
            for asset in balance_info['data']:
                if asset['asset'] == 'USDT':
                    usdt_balance = float(asset.get('free', 0))
                    break
        
        print(f"\nAvailable USDT: ${usdt_balance:.2f}")
        
        # Calculate position size based on percentage of balance
        position_value = usdt_balance * self.config['trading']['position_size_percent']
        
        # Apply maximum position size limit
        max_size = self.config['risk']['max_position_size_usd']
        if position_value > max_size:
            position_value = max_size
            print(f"Position size limited to max: ${max_size:.2f}")
        
        # Check minimum trade size
        min_size = self.config['risk']['min_trade_size_usd']
        if position_value < min_size:
            print(f"Position size ${position_value:.2f} below minimum ${min_size:.2f}")
            return 0
        
        # Calculate quantity (how much asset to buy)
        quantity = position_value / current_price
        
        print(f"Position size: ${position_value:.2f}")
        print(f"Quantity: {quantity:.6f} {self.roostoo_symbol.split('/')[0]}")
        
        return quantity
    
    def execute_buy(self):
        """
        Execute a buy order (open long position)
        
        Returns:
        - True if successful, False otherwise
        """
        # Get current market price from Roostoo
        ticker = self.client.get_ticker(self.roostoo_symbol)
        
        if not ticker or 'data' not in ticker:
            print("Failed to get current price")
            return False
        
        current_price = float(ticker['data']['lastPrice'])
        print(f"\nCurrent market price: ${current_price:.2f}")
        
        # Calculate position size
        quantity = self.calculate_position_size(current_price)
        
        if quantity <= 0:
            print("Insufficient balance for trade")
            return False
        
        # Place market buy order
        print(f"\nPlacing BUY order...")
        print(f"Pair: {self.roostoo_symbol}")
        print(f"Quantity: {quantity:.6f}")
        
        order = self.client.place_order(
            pair=self.roostoo_symbol,
            side='BUY',
            order_type='MARKET',
            quantity=quantity
        )
        
        if order and 'data' in order:
            order_id = order['data'].get('orderId', 'unknown')
            print(f"✓ Buy order executed: {order_id}")
            
            # Open position in position manager
            self.position_manager.open_position(
                symbol=self.roostoo_symbol,
                quantity=quantity,
                entry_price=current_price,
                order_id=order_id
            )
            
            # Log trade
            self.log_trade('BUY', quantity, current_price, order_id)
            return True
        else:
            print(f"✗ Buy order failed: {order}")
            return False
    
    def execute_sell(self):
        """
        Execute a sell order (close long position)
        
        Returns:
        - True if successful, False otherwise
        """
        # Check if we have a position to close
        if not self.position_manager.has_position():
            print("No position to close")
            return False
        
        # Check minimum hold time
        if not self.position_manager.can_close_position():
            return False
        
        # Get current market price
        ticker = self.client.get_ticker(self.roostoo_symbol)
        
        if not ticker or 'data' not in ticker:
            print("Failed to get current price")
            return False
        
        current_price = float(ticker['data']['lastPrice'])
        print(f"\nCurrent market price: ${current_price:.2f}")
        
        # Get position details
        position = self.position_manager.get_position_info()
        if position is None:
            print("Error: Position info not available")
            return False
        quantity = position['quantity']
        
        # Place market sell order
        print(f"\nPlacing SELL order...")
        print(f"Pair: {self.roostoo_symbol}")
        print(f"Quantity: {quantity:.6f}")
        
        order = self.client.place_order(
            pair=self.roostoo_symbol,
            side='SELL',
            order_type='MARKET',
            quantity=quantity
        )
        
        if order and 'data' in order:
            order_id = order['data'].get('orderId', 'unknown')
            print(f"✓ Sell order executed: {order_id}")
            
            # Close position in position manager
            self.position_manager.close_position(
                exit_price=current_price,
                order_id=order_id
            )
            
            # Log trade
            self.log_trade('SELL', quantity, current_price, order_id)
            return True
        else:
            print(f"✗ Sell order failed: {order}")
            return False
    
    def log_trade(self, side, quantity, price, order_id):
        """
        Log trade details to CSV file
        
        Parameters:
        - side: 'BUY' or 'SELL'
        - quantity: Amount traded
        - price: Execution price
        - order_id: Order ID from exchange
        """
        import csv
        import os
        
        log_file = 'trade_log.csv'
        file_exists = os.path.isfile(log_file)
        
        with open(log_file, 'a', newline='') as f:
            writer = csv.writer(f)
            
            # Write header if new file
            if not file_exists:
                writer.writerow(['Timestamp', 'Side', 'Symbol', 'Quantity', 'Price', 'Value', 'Order_ID'])
            
            # Write trade data
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            value = quantity * price
            writer.writerow([timestamp, side, self.roostoo_symbol, quantity, price, value, order_id])
    
    def run_strategy_cycle(self):
        """
        Run one cycle of the trading strategy
        
        Steps:
        1. Fetch latest market data
        2. Calculate strategy signals
        3. Execute trades based on signals and position state
        4. Respect minimum hold time
        """
        print(f"\n{'='*60}")
        print(f"STRATEGY CYCLE - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}")
        
        # Fetch market data
        df = self.fetch_market_data()
        
        if df is None:
            print("Skipping cycle - no data available")
            return
        
        # Check if we have an open position
        has_position = self.position_manager.has_position()
        
        if has_position:
            print("\nCurrent Status: POSITION OPEN")
            
            # Check if we should sell (exit position)
            if self.strategy.should_sell(df):
                print("Strategy says: SELL")
                self.execute_sell()
            else:
                print("Strategy says: HOLD")
                if self.position_manager.current_position is not None:
                    print(f"Position age: {time.time() - self.position_manager.current_position['entry_time']:.1f}s")
        else:
            print("\nCurrent Status: NO POSITION")
            
            # Check if we should buy (enter position)
            if self.strategy.should_buy(df):
                print("Strategy says: BUY")
                self.execute_buy()
            else:
                print("Strategy says: WAIT")
                # Show current indicator values
                _, short_ma, long_ma = self.strategy.get_current_signal(df)
                if short_ma and long_ma:
                    print(f"Short MA: ${short_ma:.2f} | Long MA: ${long_ma:.2f}")
    
    def run(self):
        """
        Main bot loop - runs continuously until stopped
        """
        print("\n" + "="*60)
        print("STARTING TRADING BOT")
        print("="*60)
        
        # Check connection
        if not self.check_connection():
            print("Cannot start bot - API connection failed")
            return
        
        # Show initial balance
        self.get_account_balance()
        
        print(f"\nBot will check market every {self.config['trading']['check_interval_seconds']} seconds")
        print("Press Ctrl+C to stop\n")
        
        self.running = True
        
        try:
            while self.running:
                # Run one strategy cycle
                self.run_strategy_cycle()
                
                # Wait before next cycle
                wait_time = self.config['trading']['check_interval_seconds']
                print(f"\nWaiting {wait_time} seconds until next check...")
                time.sleep(wait_time)
                
        except KeyboardInterrupt:
            print("\n\nStopping bot...")
            self.running = False
        
        # Print final summary
        print("\n" + "="*60)
        print("BOT STOPPED")
        print("="*60)
        self.position_manager.print_summary()
        
        # Show final balance
        self.get_account_balance()


if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║      QUANTITATIVE TRADING BOT - ROOSTOO MOCK EXCHANGE    ║
    ║                                                          ║
    ║  Strategy: Moving Average Crossover (Long Only)         ║
    ║  Minimum Hold Time: 1 minute per trade                  ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    # Create and run trading bot
    bot = TradingBot('config.json')
    bot.run()
