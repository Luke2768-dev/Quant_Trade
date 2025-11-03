"""
Roostoo API Client Module
This module handles all API communication with Roostoo Mock Exchange
using HMAC SHA256 authentication
"""

import hmac
import hashlib
import time
import requests
import json


class RoostooClient:
    """
    Client for interacting with Roostoo Mock Exchange API
    Handles authentication, order placement, and account information
    """
    
    def __init__(self, api_key, api_secret, base_url):
        """
        Initialize the API client with credentials
        
        Parameters:
        - api_key: Your Roostoo API key
        - api_secret: Your Roostoo API secret for signing requests
        - base_url: The base URL for the API (https://mock-api.roostoo.com)
        """
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url
        
    def _generate_signature(self, params):
        """
        Generate HMAC SHA256 signature for authenticated requests
        
        Steps:
        1. Sort parameters alphabetically by key
        2. Create query string in format: key1=value1&key2=value2
        3. Sign the query string using HMAC SHA256 with secret key
        
        Parameters:
        - params: Dictionary of request parameters
        
        Returns:
        - Hexadecimal signature string
        """
        # Sort parameters alphabetically by key
        sorted_params = sorted(params.items())
        
        # Create query string: key1=value1&key2=value2
        query_string = '&'.join([f"{k}={v}" for k, v in sorted_params])
        
        # Generate HMAC SHA256 signature
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        return signature, query_string
    
    def _make_request(self, method, endpoint, params=None):
        """
        Make an authenticated request to the API
        
        Parameters:
        - method: HTTP method (GET or POST)
        - endpoint: API endpoint (e.g., '/v3/balance')
        - params: Dictionary of request parameters
        
        Returns:
        - Response JSON data
        """
        if params is None:
            params = {}
        
        # Add timestamp to parameters (13-digit millisecond timestamp)
        params['timestamp'] = int(time.time() * 1000)
        
        # Generate signature
        signature, query_string = self._generate_signature(params)
        
        # Prepare headers with authentication
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
            'RST-API-KEY': self.api_key,
            'MSG-SIGNATURE': signature
        }
        
        # Build full URL
        url = f"{self.base_url}{endpoint}"
        
        # Make request based on method
        try:
            if method == 'POST':
                response = requests.post(url, data=query_string, headers=headers, timeout=10)
            else:
                response = requests.get(url, params=params, headers=headers, timeout=10)
            
            # Check if request was successful
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"API Request Error: {e}")
            return None
    
    def get_balance(self):
        """
        Get account balance information
        
        Returns:
        - Dictionary containing balance for all assets
        """
        return self._make_request('GET', '/v3/balance')
    
    def get_server_time(self):
        """
        Get current server time
        Useful for testing connectivity
        
        Returns:
        - Server timestamp
        """
        try:
            url = f"{self.base_url}/v3/serverTime"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error getting server time: {e}")
            return None
    
    def place_order(self, pair, side, order_type, quantity, price=None):
        """
        Place a new order on the exchange
        
        Parameters:
        - pair: Trading pair (e.g., 'BTC/USDT')
        - side: 'BUY' or 'SELL'
        - order_type: 'MARKET' or 'LIMIT'
        - quantity: Amount to trade
        - price: Price for limit orders (optional for market orders)
        
        Returns:
        - Order response with order ID and status
        """
        params = {
            'pair': pair,
            'side': side,
            'type': order_type,
            'quantity': quantity
        }
        
        # Add price for limit orders
        if price is not None:
            params['price'] = price
        
        return self._make_request('POST', '/v3/place_order', params)
    
    def get_open_orders(self, pair=None):
        """
        Get all open (pending) orders
        
        Parameters:
        - pair: Optional trading pair to filter orders
        
        Returns:
        - List of open orders
        """
        params = {}
        if pair:
            params['pair'] = pair
            
        return self._make_request('GET', '/v3/open_orders', params)
    
    def cancel_order(self, order_id):
        """
        Cancel a specific order
        
        Parameters:
        - order_id: ID of the order to cancel
        
        Returns:
        - Cancellation confirmation
        """
        params = {'orderId': order_id}
        return self._make_request('POST', '/v3/cancel_order', params)
    
    def get_ticker(self, pair):
        """
        Get current market price for a trading pair
        
        Parameters:
        - pair: Trading pair (e.g., 'BTC/USDT')
        
        Returns:
        - Current price and market data
        """
        try:
            url = f"{self.base_url}/v3/ticker"
            params = {'pair': pair}
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error getting ticker: {e}")
            return None


if __name__ == "__main__":
    # Test the API client
    with open('config.json', 'r') as f:
        config = json.load(f)
    
    client = RoostooClient(
        config['api']['api_key'],
        config['api']['api_secret'],
        config['api']['base_url']
    )
    
    print("Testing Roostoo API Client...")
    print("\n1. Server Time:")
    print(client.get_server_time())
    
    print("\n2. Account Balance:")
    print(client.get_balance())
    
    print("\n3. Market Ticker (BTC/USDT):")
    print(client.get_ticker('BTC/USDT'))
