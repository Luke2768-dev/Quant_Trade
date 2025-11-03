"""
Simple Data Generator Module
Creates synthetic price data for strategy testing when historical data is unavailable
Uses current market price from Roostoo and generates realistic price movements
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta


class SimpleDataGenerator:
    """
    Generates synthetic price data for backtesting
    Uses random walk with drift to simulate realistic price movements
    """
    
    def __init__(self):
        """Initialize the data generator"""
        pass
    
    def generate_price_series(self, base_price, num_points=100, volatility=0.002):
        """
        Generate a synthetic price series using geometric Brownian motion
        
        Parameters:
        - base_price: Starting price (e.g., current market price)
        - num_points: Number of data points to generate
        - volatility: Price volatility (default: 0.002 = 0.2% per minute)
        
        Returns:
        - Pandas DataFrame with OHLCV data
        """
        # Initialize arrays for OHLCV data
        timestamps = []
        opens = []
        highs = []
        lows = []
        closes = []
        volumes = []
        
        # Starting values
        current_price = base_price
        current_time = datetime.now() - timedelta(minutes=num_points)
        
        # Generate each candle
        for i in range(num_points):
            # Update timestamp (1 minute intervals)
            timestamps.append(current_time)
            current_time += timedelta(minutes=1)
            
            # Generate price movement (geometric Brownian motion)
            # Random return with small drift
            returns = np.random.normal(0.0001, volatility)
            
            # Calculate open price from previous close
            open_price = current_price
            
            # Calculate close price
            close_price = open_price * (1 + returns)
            
            # Generate high and low within the candle
            # High is above both open and close
            high_price = max(open_price, close_price) * (1 + abs(np.random.normal(0, volatility/2)))
            
            # Low is below both open and close  
            low_price = min(open_price, close_price) * (1 - abs(np.random.normal(0, volatility/2)))
            
            # Generate random volume (simplified)
            volume = np.random.uniform(0.1, 2.0)
            
            # Store values
            opens.append(open_price)
            highs.append(high_price)
            lows.append(low_price)
            closes.append(close_price)
            volumes.append(volume)
            
            # Update current price for next candle
            current_price = close_price
        
        # Create DataFrame
        df = pd.DataFrame({
            'timestamp': timestamps,
            'open': opens,
            'high': highs,
            'low': lows,
            'close': closes,
            'volume': volumes
        })
        
        return df
    
    def add_trend(self, df, trend='neutral'):
        """
        Add a trend to existing price data
        
        Parameters:
        - df: DataFrame with price data
        - trend: 'up', 'down', or 'neutral'
        
        Returns:
        - Modified DataFrame with trend
        """
        if trend == 'up':
            # Add upward drift
            drift = np.linspace(0, 0.05, len(df))
            df['close'] = df['close'] * (1 + drift)
        elif trend == 'down':
            # Add downward drift
            drift = np.linspace(0, -0.05, len(df))
            df['close'] = df['close'] * (1 + drift)
        
        # Recalculate high and low to maintain consistency
        df['high'] = df[['open', 'close']].max(axis=1) * 1.001
        df['low'] = df[['open', 'close']].min(axis=1) * 0.999
        
        return df


if __name__ == "__main__":
    # Test the generator
    print("Testing Simple Data Generator...")
    
    generator = SimpleDataGenerator()
    
    # Generate sample data starting at $50,000
    df = generator.generate_price_series(base_price=50000, num_points=100)
    
    print("\nGenerated Price Data:")
    print(f"Total points: {len(df)}")
    print(f"\nFirst 5 rows:")
    print(df.head())
    print(f"\nLast 5 rows:")
    print(df.tail())
    
    print(f"\nPrice Statistics:")
    print(f"Start Price: ${df.iloc[0]['close']:.2f}")
    print(f"End Price: ${df.iloc[-1]['close']:.2f}")
    print(f"Min Price: ${df['low'].min():.2f}")
    print(f"Max Price: ${df['high'].max():.2f}")
