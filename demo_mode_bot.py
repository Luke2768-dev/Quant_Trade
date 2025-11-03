"""
Demo Trading Bot (Simulation Mode)
Fully functional trading bot that simulates trading without requiring Roostoo API access
Perfect for testing and demonstrating the strategy
"""

import json
import time
from datetime import datetime
import pandas as pd
import numpy as np

from simple_data_generator import SimpleDataGenerator
from strategy import MovingAverageCrossover
from position_manager import PositionManager


class DemoTradingBot:
    """
    Demo trading bot that simulates the complete trading environment
    
    Features:
    - Simulates account balance
    - Generates realistic price data
    - Executes strategy-based trades
    - Tracks positions and P&L
    - Full logging of all activities
    """
    
    def __init__(self, config_file='config.json'):
        """
        Initialize the demo trading bot
        
        Parameters:
        - config_file: Path to JSON configuration file
        """
        # Load configuration
        print("Loading configuration...")
        with open(config_file, 'r') as f:
            self.config = json.load(f)
        
        # Simulated account balance
        self.balance_usd = 50000.0  # Starting with $50,000 (typical mock exchange amount)
        self.balance_btc = 0.0
        
        # Initialize data generator
        print("Setting up data generator...")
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
        self.current_price = 69000.0  # Starting BTC price (example)
        self.symbol = self.config['trading']['symbol']
        
        # Price update parameters
        self.price_volatility = 0.002  # 0.2% per update
        
        print(f"\nBot initialized for {self.symbol} (DEMO MODE)")
        print(f"Strategy: {self.config['strategy']['name']}")
        print(f"Minimum hold time: {self.config['trading']['min_hold_seconds']} seconds")
        print(f"Position size: {self.config['trading']['position_size_percent']*100}% of balance")
        print(f"\nStarting balance: ${self.balance_usd:.2f}")
        print(f"Starting BTC price: ${self.current_price:.2f}")
    
    def update_market_price(self):
        """
        Simulate realistic price movement
        Updates current price with random walk
        """
        # Random price change (geometric Brownian motion)
        change = np.random.normal(0, self.price_volatility)
        self.current_price = self.current_price * (1 + change)
        
        # Ensure price stays positive and reasonable
        self.current_price = max(self.current_price, 1000)
    
    def get_account_balance(self):
        """
        Get simulated account balance
        
        Returns:
        - Balance information
        """
        print(f"\nAccount Balance (DEMO):")
        print(f"  USD: ${self.balance_usd:.2f}")
        print(f"  BTC: {self.balance_btc:.6f}")
        
        total_value = self.balance_usd + (self.balance_btc * self.current_price)
        print(f"  Total Value: ${total_value:.2f}")
        
        return {
            'usd': self.balance_usd,
            'btc': self.balance_btc,
            'total_value': total_value
        }
    
    def generate_market_data(self):
        """
        Generate synthetic market data for strategy analysis
        
        Returns:
        - DataFrame with price data
        """
        print(f"\nGenerating market data...")
        print(f"Current price: ${self.current_price:.2f}")
        
        # Generate synthetic price data
        num_points = self.config['strategy']['data_points']
        
        df = self.data_generator.generate_price_series(
            base_price=self.current_price,
            num_points=num_points,
            volatility=0.001
        )
        
        # Update current price to match latest generated price
        self.current_price = df.iloc[-1]['close']
        
        print(f"Generated {len(df)} data points")
        
        self.price_data = df
        return df
    
    def calculate_position_size(self):
        """
        Calculate position size based on available balance
        
        Returns:
        - Quantity of BTC to trade
        """
        print(f"\nAvailable USD: ${self.balance_usd:.2f}")
        
        # Calculate position size based on percentage of balance
        position_value = self.balance_usd * self.config['trading']['position_size_percent']
        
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
        
        # Calculate quantity
        quantity = position_value / self.current_price
        
        print(f"Position size: ${position_value:.2f}")
        print(f"Quantity: {quantity:.6f} BTC")
        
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
            print("Insufficient balance for trade")
            return False
        
        # Execute trade (simulated)
        cost = quantity * self.current_price
        
        print(f"\nExecuting BUY order (DEMO)...")
        print(f"Quantity: {quantity:.6f} BTC")
        print(f"Price: ${self.current_price:.2f}")
        print(f"Cost: ${cost:.2f}")
        
        # Update balances
        self.balance_usd -= cost
        self.balance_btc += quantity
        
        # Open position in position manager
        self.position_manager.open_position(
            symbol=self.symbol,
            quantity=quantity,
            entry_price=self.current_price,
            order_id=f"DEMO_{int(time.time())}"
        )
        
        # Log trade
        self.log_trade('BUY', quantity, self.current_price)
        
        print("✓ Buy order executed (DEMO)")
        return True
    
    def execute_sell(self):
        """
        Execute a simulated sell order
        
        Returns:
        - True if successful, False otherwise
        """
        # Check if we have a position
        if not self.position_manager.has_position():
            print("No position to close")
            return False
        
        # Check minimum hold time
        if not self.position_manager.can_close_position():
            return False
        
        # Get position details
        position = self.position_manager.get_position_info()
        if position is None:
            return False
        
        quantity = position['quantity']
        
        # Execute trade (simulated)
        proceeds = quantity * self.current_price
        
        print(f"\nExecuting SELL order (DEMO)...")
        print(f"Quantity: {quantity:.6f} BTC")
        print(f"Price: ${self.current_price:.2f}")
        print(f"Proceeds: ${proceeds:.2f}")
        
        # Update balances
        self.balance_usd += proceeds
        self.balance_btc -= quantity
        
        # Close position
        self.position_manager.close_position(
            exit_price=self.current_price,
            order_id=f"DEMO_{int(time.time())}"
        )
        
        # Log trade
        self.log_trade('SELL', quantity, self.current_price)
        
        print("✓ Sell order executed (DEMO)")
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
        import os
        
        log_file = 'trade_log_demo.csv'
        file_exists = os.path.isfile(log_file)
        
        with open(log_file, 'a', newline='') as f:
            writer = csv.writer(f)
            
            if not file_exists:
                writer.writerow(['Timestamp', 'Side', 'Symbol', 'Quantity', 'Price', 'Value', 'Balance_USD', 'Balance_BTC'])
            
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            value = quantity * price
            writer.writerow([timestamp, side, self.symbol, quantity, price, value, self.balance_usd, self.balance_btc])
    
    def run_strategy_cycle(self):
        """
        Run one cycle of the trading strategy
        """
        print(f"\n{'='*60}")
        print(f"STRATEGY CYCLE - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}")
        
        # Update market price
        self.update_market_price()
        
        # Generate market data
        df = self.generate_market_data()
        
        if df is None:
            print("Skipping cycle - no data available")
            return
        
        # Check position status
        has_position = self.position_manager.has_position()
        
        if has_position:
            print("\nCurrent Status: POSITION OPEN")
            
            # Check if we should sell
            if self.strategy.should_sell(df):
                print("Strategy says: SELL")
                self.execute_sell()
            else:
                print("Strategy says: HOLD")
                if self.position_manager.current_position is not None:
                    print(f"Position age: {time.time() - self.position_manager.current_position['entry_time']:.1f}s")
        else:
            print("\nCurrent Status: NO POSITION")
            
            # Check if we should buy
            if self.strategy.should_buy(df):
                print("Strategy says: BUY")
                self.execute_buy()
            else:
                print("Strategy says: WAIT")
                _, short_ma, long_ma = self.strategy.get_current_signal(df)
                if short_ma and long_ma:
                    print(f"Short MA: ${short_ma:.2f} | Long MA: ${long_ma:.2f}")
    
    def run(self, max_cycles=None):
        """
        Main bot loop
        
        Parameters:
        - max_cycles: Maximum number of cycles to run (None = infinite)
        """
        print("\n" + "="*60)
        print("STARTING DEMO TRADING BOT")
        print("="*60)
        
        # Show initial balance
        self.get_account_balance()
        
        print(f"\nBot will check market every {self.config['trading']['check_interval_seconds']} seconds")
        if max_cycles:
            print(f"Running for {max_cycles} cycles")
        print("Press Ctrl+C to stop\n")
        
        self.running = True
        cycle_count = 0
        
        try:
            while self.running:
                # Run one strategy cycle
                self.run_strategy_cycle()
                
                cycle_count += 1
                if max_cycles and cycle_count >= max_cycles:
                    print(f"\nReached maximum cycles ({max_cycles})")
                    break
                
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
        self.get_account_balance()


if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║        DEMO QUANTITATIVE TRADING BOT                     ║
    ║                                                          ║
    ║  Strategy: Moving Average Crossover (Long Only)         ║
    ║  Minimum Hold Time: 1 minute per trade                  ║
    ║  Mode: SIMULATION (No real API needed)                  ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    # Create and run demo bot
    bot = DemoTradingBot('config.json')
    bot.run(max_cycles=20)  # Run for 20 cycles then stop
