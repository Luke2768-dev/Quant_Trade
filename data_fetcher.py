
"""
Data Fetcher Module
Downloads historical cryptocurrency data from Binance Vision
for backtesting and analysis
"""

import requests
import pandas as pd
import io
import time
from datetime import datetime, timedelta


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
            
            print(f"Successfully fetched {len(df)} data points for {date}")
            return df
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching data for {date}: {e}")
            return None
        except Exception as e:
            print(f"Error processing data for {date}: {e}")
            return None
    
    def fetch_date_range(self, symbol='BTCUSDT', interval='1m', start_date='2022-01-01', end_date='2023-01-01'):
        """
        Fetch historical data for a date range
        
        Parameters:
        - symbol: Trading symbol (e.g., 'BTCUSDT')
        - interval: Time interval (e.g., '1m', '5m', '1h')
        - start_date: Start date in format 'YYYY-MM-DD'
        - end_date: End date in format 'YYYY-MM-DD'
        
        Returns:
        - Combined DataFrame with all data
        """
        print(f"\nFetching {symbol} {interval} data from {start_date} to {end_date}...")
        
        all_data = []
        
        # Parse dates
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')
        
        # Iterate through each day
        current = start
        total_days = (end - start).days
        day_count = 0
        
        while current < end:
            date_str = current.strftime('%Y-%m-%d')
            
            # Fetch data for this date
            df = self.fetch_daily_klines(symbol, interval, date_str)
            
            if df is not None and len(df) > 0:
                all_data.append(df)
            
            # Move to next day
            current += timedelta(days=1)
            day_count += 1
            
            # Progress indicator
            if day_count % 10 == 0:
                print(f"Progress: {day_count}/{total_days} days fetched")
            
            # Small delay to be respectful to the server
            time.sleep(0.1)
        
        # Combine all data
        if all_data:
            combined_df = pd.concat(all_data, ignore_index=True)
            combined_df = combined_df.sort_values('timestamp').reset_index(drop=True)
            print(f"\n✓ Total data points fetched: {len(combined_df):,}")
            print(f"✓ Date range: {combined_df.iloc[0]['timestamp']} to {combined_df.iloc[-1]['timestamp']}")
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
    print("\nFetching BTC/USDT 1-minute data from Jan 2022 to Jan 2023...")
    
    # Fetch historical data for backtesting
    data = fetcher.fetch_date_range(
        symbol='BTCUSDT',
        interval='1m',
        start_date='2022-01-01',
        end_date='2022-01-07'
    )
    
    if data is not None:
        print("\nFirst 5 rows:")
        print(data.head())
        print("\nLast 5 rows:")
        print(data.tail())
        print("\nData summary:")
        print(data.describe())
        
        # Save to CSV for future use
        output_file = 'historical_data_2022.csv'
        data.to_csv(output_file, index=False)
        print(f"\n✓ Data saved to {output_file}")
