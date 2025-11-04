"""
Trading Strategy Module
Implements simple moving average crossover strategy
Generates BUY signals when short-term average crosses above long-term average
"""

import pandas as pd
import numpy as np


class MovingAverageCrossover:
    """
    Simple Moving Average (SMA) Crossover Strategy
    
    Strategy Logic:
    - Calculate two moving averages: short-term and long-term
    - BUY signal: when short MA crosses above long MA (bullish trend)
    - HOLD position: maintain position unless clear sell signal appears
    - SELL signal: only when short MA crosses below long MA (bearish crossover)
    
    This is a long-only strategy (only buys, no short selling)
    Positions are held until a definitive sell signal occurs
    """
    
    def __init__(self, short_window=5, long_window=20):
        """
        Initialize the strategy with parameters
        
        Parameters:
        - short_window: Number of periods for short-term moving average (default: 5)
        - long_window: Number of periods for long-term moving average (default: 20)
        """
        self.short_window = short_window
        self.long_window = long_window
        
    def calculate_signals(self, df):
        """
        Calculate trading signals based on moving average crossover
        
        Parameters:
        - df: DataFrame with price data (must have 'close' column)
        
        Returns:
        - DataFrame with added columns: short_ma, long_ma, signal
        """
        # Make a copy to avoid modifying original data
        data = df.copy()
        
        # Calculate short-term moving average (fast MA)
        # This responds quickly to price changes
        data['short_ma'] = data['close'].rolling(window=self.short_window).mean()
        
        # Calculate long-term moving average (slow MA)
        # This smooths out longer-term trends
        data['long_ma'] = data['close'].rolling(window=self.long_window).mean()
        
        # Initialize signal column (0 = no signal, 1 = buy, -1 = sell)
        data['signal'] = 0
        
        # Generate signals based on crossover
        # When short MA > long MA, it indicates an uptrend (buy signal)
        # When short MA < long MA, it indicates a downtrend (sell signal)
        for i in range(1, len(data)):
            # Check if we have valid moving averages (not NaN)
            if pd.notna(data['short_ma'].iloc[i]) and pd.notna(data['long_ma'].iloc[i]):
                
                # Bullish crossover: short MA crosses ABOVE long MA
                # Previous: short MA was below long MA
                # Current: short MA is above long MA
                if (data['short_ma'].iloc[i] > data['long_ma'].iloc[i] and 
                    data['short_ma'].iloc[i-1] <= data['long_ma'].iloc[i-1]):
                    data.loc[data.index[i], 'signal'] = 1  # BUY signal
                
                # Bearish crossover: short MA crosses BELOW long MA
                # Previous: short MA was above long MA
                # Current: short MA is below long MA
                elif (data['short_ma'].iloc[i] < data['long_ma'].iloc[i] and 
                      data['short_ma'].iloc[i-1] >= data['long_ma'].iloc[i-1]):
                    data.loc[data.index[i], 'signal'] = -1  # SELL signal
        
        return data
    
    def get_current_signal(self, df):
        """
        Get the most recent trading signal
        
        Parameters:
        - df: DataFrame with price data
        
        Returns:
        - Signal value: 1 (buy), -1 (sell), or 0 (hold/no signal)
        - Short MA value
        - Long MA value
        """
        # Calculate signals
        data = self.calculate_signals(df)
        
        # Get the latest signal
        if len(data) > 0:
            latest = data.iloc[-1]
            return latest['signal'], latest['short_ma'], latest['long_ma']
        
        return 0, None, None
    
    def should_buy(self, df):
        """
        Check if we should open a new long position
        Long-only strategy - no shorting allowed
        
        Parameters:
        - df: DataFrame with price data
        
        Returns:
        - True if buy signal detected, False otherwise
        """
        signal, short_ma, long_ma = self.get_current_signal(df)
        
        # Only buy on positive crossover signal (long-only, no shorting)
        if signal == 1:
            print(f"BUY Signal: Short MA ({short_ma:.2f}) crossed above Long MA ({long_ma:.2f})")
            return True
        
        # Wait for clear buy signal before entering position
        return False
    
    def should_sell(self, df):
        """
        Check if we should close existing long position
        Only sells on clear bearish crossover signal
        Otherwise holds position (no shorting, long-only strategy)
        
        Parameters:
        - df: DataFrame with price data
        
        Returns:
        - True if sell signal detected, False otherwise (hold position)
        """
        signal, short_ma, long_ma = self.get_current_signal(df)
        
        # Only sell on definitive negative crossover signal
        # If no clear signal, continue holding the position
        if signal == -1:
            print(f"SELL Signal: Short MA ({short_ma:.2f}) crossed below Long MA ({long_ma:.2f})")
            return True
        
        # Hold position if no clear sell signal
        if short_ma and long_ma:
            print(f"HOLD Position: Short MA ({short_ma:.2f}) vs Long MA ({long_ma:.2f}) - No clear sell signal")
        
        return False


if __name__ == "__main__":
    # Test the strategy with sample data
    print("Testing Moving Average Crossover Strategy...")
    
    # Create sample price data
    dates = pd.date_range(start='2024-01-01', periods=50, freq='1min')
    
    # Simulate price trend: upward then downward
    prices = [100 + i + np.random.randn()*0.5 for i in range(25)]  # Uptrend
    prices += [125 - i + np.random.randn()*0.5 for i in range(25)]  # Downtrend
    
    df = pd.DataFrame({
        'timestamp': dates,
        'close': prices
    })
    
    # Initialize strategy
    strategy = MovingAverageCrossover(short_window=5, long_window=10)
    
    # Calculate signals
    result = strategy.calculate_signals(df)
    
    print("\nSample data with signals:")
    print(result[['timestamp', 'close', 'short_ma', 'long_ma', 'signal']].tail(15))
    
    # Check for buy/sell signals
    print("\nChecking latest signal:")
    print(f"Should buy: {strategy.should_buy(df)}")
    print(f"Should sell: {strategy.should_sell(df)}")
