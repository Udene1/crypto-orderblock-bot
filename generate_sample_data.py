"""
Generate sample ETH/USDT 1hr data for offline demo
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_sample_data(bars=450, start_price=2500):
    """Generate realistic-looking OHLCV data with trends and volatility"""
    np.random.seed(42)
    
    timestamps = [datetime.now() - timedelta(hours=bars-i) for i in range(bars)]
    
    # Generate price movements with trends
    close_prices = [start_price]
    for i in range(1, bars):
        # Add trend (slight upward bias)
        trend = np.random.choice([1, -1], p=[0.52, 0.48])
        volatility = np.random.uniform(0.005, 0.02)  # 0.5-2% moves
        change = close_prices[-1] * volatility * trend
        
        # Add occasional larger moves (breakouts)
        if np.random.random() < 0.05:
            change *= np.random.uniform(2, 4)
        
        new_price = close_prices[-1] + change
        close_prices.append(max(new_price, 100))  # Floor at 100
    
    # Generate OHLCV
    data = []
    for i, close in enumerate(close_prices):
        high_offset = close * np.random.uniform(0.001, 0.015)
        low_offset = close * np.random.uniform(0.001, 0.015)
        open_price = close_prices[i-1] if i > 0 else close * 0.99
        
        high = max(open_price, close) + high_offset
        low = min(open_price, close) - low_offset
        volume = np.random.uniform(5000, 50000) * (1 + abs(close - open_price) / close)
        
        data.append({
            'timestamp': timestamps[i],
            'Open': open_price,
            'High': high,
            'Low': low,
            'Close': close,
            'Volume': volume
        })
    
    df = pd.DataFrame(data)
    df.set_index('timestamp', inplace=True)
    return df

if __name__ == "__main__":
    df = generate_sample_data()
    df.to_csv('sample_eth_data.csv')
    print(f"Generated {len(df)} bars of sample data")
    print(f"Date range: {df.index[0]} to {df.index[-1]}")
    print(f"Price range: ${df['Close'].min():.2f} - ${df['Close'].max():.2f}")
