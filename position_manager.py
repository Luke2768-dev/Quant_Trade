"""
Position Manager Module
Manages trading positions and enforces minimum holding period
Tracks entry/exit times and calculates profit/loss
"""

import time
from datetime import datetime


class PositionManager:
    """
    Manages trading positions with enforcement of minimum hold time
    Tracks when positions are opened and ensures they're held for required duration
    """
    
    def __init__(self, min_hold_seconds=60):
        """
        Initialize position manager
        
        Parameters:
        - min_hold_seconds: Minimum time to hold a position (default: 60 seconds = 1 minute)
        """
        self.min_hold_seconds = min_hold_seconds
        self.current_position = None
        self.position_history = []
        
    def open_position(self, symbol, quantity, entry_price, order_id=None):
        """
        Open a new long position
        
        Parameters:
        - symbol: Trading pair (e.g., 'BTC/USDT')
        - quantity: Amount of asset purchased
        - entry_price: Price at which position was entered
        - order_id: Order ID from exchange
        
        Returns:
        - True if position opened successfully, False if position already exists
        """
        # Check if we already have an open position
        if self.current_position is not None:
            print("Warning: Already have an open position. Close it first.")
            return False
        
        # Record position details
        self.current_position = {
            'symbol': symbol,
            'quantity': quantity,
            'entry_price': entry_price,
            'entry_time': time.time(),
            'entry_datetime': datetime.now(),
            'order_id': order_id,
            'status': 'open'
        }
        
        print(f"\n{'='*60}")
        print(f"POSITION OPENED")
        print(f"{'='*60}")
        print(f"Symbol: {symbol}")
        print(f"Quantity: {quantity}")
        print(f"Entry Price: ${entry_price:.2f}")
        print(f"Entry Time: {self.current_position['entry_datetime'].strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Order ID: {order_id}")
        print(f"{'='*60}\n")
        
        return True
    
    def can_close_position(self):
        """
        Check if current position can be closed (minimum hold time elapsed)
        
        Returns:
        - True if position can be closed, False otherwise
        """
        # No position to close
        if self.current_position is None:
            return False
        
        # Calculate how long the position has been held
        current_time = time.time()
        time_held = current_time - self.current_position['entry_time']
        
        # Check if minimum hold time has elapsed
        if time_held >= self.min_hold_seconds:
            return True
        else:
            remaining = self.min_hold_seconds - time_held
            print(f"Position must be held for {remaining:.1f} more seconds (min: {self.min_hold_seconds}s)")
            return False
    
    def close_position(self, exit_price, order_id=None):
        """
        Close the current position and calculate profit/loss
        
        Parameters:
        - exit_price: Price at which position was exited
        - order_id: Exit order ID from exchange
        
        Returns:
        - Dictionary with position details and P&L, or None if can't close
        """
        # Check if we have a position to close
        if self.current_position is None:
            print("No open position to close")
            return None
        
        # Check minimum hold time
        if not self.can_close_position():
            return None
        
        # Calculate profit/loss
        entry_price = self.current_position['entry_price']
        quantity = self.current_position['quantity']
        
        # P&L calculation for long position
        # Profit = (Exit Price - Entry Price) * Quantity
        pnl = (exit_price - entry_price) * quantity
        pnl_percent = ((exit_price - entry_price) / entry_price) * 100
        
        # Calculate position value
        entry_value = entry_price * quantity
        exit_value = exit_price * quantity
        
        # Calculate hold duration
        exit_time = time.time()
        exit_datetime = datetime.now()
        hold_duration = exit_time - self.current_position['entry_time']
        
        # Create position summary
        position_summary = {
            'symbol': self.current_position['symbol'],
            'quantity': quantity,
            'entry_price': entry_price,
            'exit_price': exit_price,
            'entry_time': self.current_position['entry_datetime'],
            'exit_time': exit_datetime,
            'hold_duration_seconds': hold_duration,
            'entry_value': entry_value,
            'exit_value': exit_value,
            'pnl': pnl,
            'pnl_percent': pnl_percent,
            'entry_order_id': self.current_position['order_id'],
            'exit_order_id': order_id,
            'status': 'closed'
        }
        
        # Add to position history
        self.position_history.append(position_summary)
        
        # Print position summary
        print(f"\n{'='*60}")
        print(f"POSITION CLOSED")
        print(f"{'='*60}")
        print(f"Symbol: {self.current_position['symbol']}")
        print(f"Quantity: {quantity}")
        print(f"Entry Price: ${entry_price:.2f}")
        print(f"Exit Price: ${exit_price:.2f}")
        print(f"Hold Duration: {hold_duration:.1f} seconds")
        print(f"Entry Value: ${entry_value:.2f}")
        print(f"Exit Value: ${exit_value:.2f}")
        print(f"P&L: ${pnl:.2f} ({pnl_percent:+.2f}%)")
        print(f"Exit Order ID: {order_id}")
        print(f"{'='*60}\n")
        
        # Clear current position
        self.current_position = None
        
        return position_summary
    
    def has_position(self):
        """
        Check if there is an active position
        
        Returns:
        - True if position exists, False otherwise
        """
        return self.current_position is not None
    
    def get_position_info(self):
        """
        Get information about current position
        
        Returns:
        - Position dictionary or None if no position
        """
        return self.current_position
    
    def get_total_pnl(self):
        """
        Calculate total profit/loss across all closed positions
        
        Returns:
        - Total P&L amount
        """
        if not self.position_history:
            return 0.0
        
        total_pnl = sum([pos['pnl'] for pos in self.position_history])
        return total_pnl
    
    def get_win_rate(self):
        """
        Calculate win rate (percentage of profitable trades)
        
        Returns:
        - Win rate as percentage (0-100)
        """
        if not self.position_history:
            return 0.0
        
        winning_trades = sum([1 for pos in self.position_history if pos['pnl'] > 0])
        total_trades = len(self.position_history)
        
        return (winning_trades / total_trades) * 100
    
    def print_summary(self):
        """
        Print trading performance summary
        """
        print(f"\n{'='*60}")
        print(f"TRADING SUMMARY")
        print(f"{'='*60}")
        print(f"Total Trades: {len(self.position_history)}")
        
        if self.position_history:
            print(f"Total P&L: ${self.get_total_pnl():.2f}")
            print(f"Win Rate: {self.get_win_rate():.1f}%")
            
            winning_trades = [pos for pos in self.position_history if pos['pnl'] > 0]
            losing_trades = [pos for pos in self.position_history if pos['pnl'] <= 0]
            
            print(f"Winning Trades: {len(winning_trades)}")
            print(f"Losing Trades: {len(losing_trades)}")
            
            if winning_trades:
                avg_win = sum([pos['pnl'] for pos in winning_trades]) / len(winning_trades)
                print(f"Average Win: ${avg_win:.2f}")
            
            if losing_trades:
                avg_loss = sum([pos['pnl'] for pos in losing_trades]) / len(losing_trades)
                print(f"Average Loss: ${avg_loss:.2f}")
        
        print(f"{'='*60}\n")


if __name__ == "__main__":
    # Test the position manager
    print("Testing Position Manager...")
    
    manager = PositionManager(min_hold_seconds=5)  # 5 seconds for testing
    
    # Open a position
    manager.open_position('BTC/USDT', 0.001, 50000.0, 'order_123')
    
    print("\nWaiting for minimum hold time...")
    print(f"Can close now? {manager.can_close_position()}")
    
    time.sleep(6)  # Wait 6 seconds
    
    print(f"Can close now? {manager.can_close_position()}")
    
    # Close position with profit
    manager.close_position(51000.0, 'order_124')
    
    # Print summary
    manager.print_summary()
