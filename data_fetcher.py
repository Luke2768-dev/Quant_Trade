"""
Data Fetcher Module
Downloads historical cryptocurrency data from Binance Vision
for backtesting and analysis
"""

import requests
import pandas as pd
import io
import time
from datetime import datetime


class BinanceDataFetcher:
    """
    Fetches historical kline/candlestick data from Binance Vision
    Data is publicly available and does not require authentication
    """
    
    def __init__(self):
        """
        Initialize the data fetcher with base URL
        """
        self.base_url = "https://data.binance.vision/data/spot/daily/klines"
        
    def fetch_daily_klines(self, symbol, interval, date):
        """
        Fetch kline data for a specific day
        
        Parameters:
        - symbol: Trading symbol (e.g., 'BTCUSDT')
        - interval: Time interval (e.g., '1m', '5m', '1h')
        - date: Date in format 'YYYY-MM-DD'
        
        Returns:
        - Pandas DataFrame with OHLCV data or None if error
        """
        # Construct URL for the data file
        # Format: https://data.binance.vision/data/spot/daily/klines/BTCUSDT/1m/BTCUSDT-1m-2024-01-01.zip
        url = f"{self.base_url}/{symbol}/{interval}/{symbol}-{interval}-{date}.zip"
        
        try:
            print(f"Fetching data from: {url}")
            
            # Download the ZIP file
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            
            # Read CSV data from ZIP file
            # Binance data format: Open time, Open, High, Low, Close, Volume, Close time, Quote volume, Trades, Taker buy base, Taker buy quote, Ignore
            df = pd.read_csv(
                io.BytesIO(response.content),
                compression='zip',
                header=None,
                names=['open_time', 'open', 'high', 'low', 'close', 'volume', 
                       'close_time', 'quote_volume', 'trades', 'taker_buy_base',
                       'taker_buy_quote', 'ignore']
            )
            
            # Convert timestamps from milliseconds to datetime
            df['timestamp'] = pd.to_datetime(df['open_time'], unit='ms')
            
            # Convert price and volume columns to float
            price_columns = ['open', 'high', 'low', 'close', 'volume']
            for col in price_columns:
                df[col] = df[col].astype(float)
            
            # Select relevant columns
            df = df[['timestamp', 'open', 'high', 'low', 'close', 'volume']]
            
            print(f"Successfully fetched {len(df)} data points")
            return df
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching data: {e}")
            return None
        except Exception as e:
            print(f"Error processing data: {e}")
            return None
    
    def fetch_recent_data(self, symbol='BTCUSDT', interval='1m', days=1):
        """
        Fetch recent historical data for multiple days
        
        Parameters:
        - symbol: Trading symbol (e.g., 'BTCUSDT')
        - interval: Time interval (e.g., '1m', '5m', '1h')
        - days: Number of recent days to fetch
        
        Returns:
        - Combined DataFrame with all data
        """
        all_data = []
        
        # Get today's date and work backwards
        from datetime import datetime, timedelta
        
        # Try to fetch data from a few days ago to avoid future dates
        # Binance Vision data has a delay, use data from a week ago to be safe
        for i in range(days + 7, 7, -1):
            # Calculate date
            target_date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
            
            # Fetch data for this date
            df = self.fetch_daily_klines(symbol, interval, target_date)
            
            if df is not None:
                all_data.append(df)
            
            # Small delay to be respectful to the server
            time.sleep(0.5)
        
        # Combine all data
        if all_data:
            combined_df = pd.concat(all_data, ignore_index=True)
            combined_df = combined_df.sort_values('timestamp').reset_index(drop=True)
            print(f"\nTotal data points: {len(combined_df)}")
            return combined_df
        else:
            print("No data fetched")
            return None
    
    def get_latest_price_from_data(self, df):
        """
        Get the most recent closing price from the dataframe
        
        Parameters:
        - df: DataFrame with price data
        
        Returns:
        - Latest closing price
        """
        if df is not None and len(df) > 0:
            return df.iloc[-1]['close']
        return None


if __name__ == "__main__":
    # Test the data fetcher
    fetcher = BinanceDataFetcher()
    
    print("Testing Binance Data Fetcher...")
    print("\nFetching BTC/USDT 1-minute data for the last 2 days...")
    
    # Fetch recent data
    data = fetcher.fetch_recent_data(symbol='BTCUSDT', interval='1m', days=2)
    
    if data is not None:
        print("\nFirst 5 rows:")
        print(data.head())
        print("\nLast 5 rows:")
        print(data.tail())
        print("\nData summary:")
        print(data.describe())
