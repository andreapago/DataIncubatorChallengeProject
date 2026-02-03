import sys
import matplotlib.pyplot as plt
from feeds import DataFeed
from analysis import MarketAnalyzer
import pandas as pd

from datetime import datetime, timedelta

import mplfinance as mpf

def main():
    print("=== Stock Sentiment Alpha Signal Tool ===")
    
    feed = DataFeed()
    analyzer = MarketAnalyzer()
    
    # Get symbols
    symbols = feed.get_dow_jones_symbols()
    
    # Just running for one symbol for demo purposes, or let user pick
    target_symbol = "AAPL"
    if len(sys.argv) > 1:
        target_symbol = sys.argv[1].upper()
        
    print(f"Analyzing {target_symbol}...")
    
    # 1. Fetch Data
    # Fetching 5 days as requested. Yahoo doesn't support 10m, using 15m as closest valid alternative.
    start_date = (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d')
    price_df = feed.get_stock_price(target_symbol, interval="15m", start=start_date)
    messages = feed.get_reddit_sentiment(target_symbol)
    
    if not price_df.empty:
        print(f"Data Range: {price_df.index.min()} to {price_df.index.max()}")
    
    print(f"Retrieved {len(price_df)} price points and {len(messages)} messages.")
    
    if price_df.empty:
        print("No price data available. Exiting.")
        return

    # 2. Process
    merged_df, signal = analyzer.process_signals(price_df, messages)
    
    # 3. Output Results
    correlation = analyzer.calculate_correlation(merged_df)
    
    print("\n" + "="*30)
    print(f"RESULTS FOR {target_symbol}")
    print("="*30)
    print(f"Data from {merged_df.index.min()} to {merged_df.index.max()}")
    print(f"Correlation (Price vs Sentiment): {correlation:.4f}")
    print(f"ALPHA SIGNAL: {signal}")
    print("="*30 + "\n")
    
    # Debug prints removed for cleaner output
    # 4. Plot
    plot_results(merged_df, target_symbol, signal)

def plot_results(df, symbol, signal):
    # Ensure index is datetime and dataframe has OHLC columns
    # yfinance gives Open, High, Low, Close. Perfect.
    
    # Create an addplot for the sentiment
    # We want sentiment on a separate panel (panel 1, since price is panel 0)
    ap = mpf.make_addplot(df['sentiment_ma'], panel=1, color='orange', ylabel='Sentiment')
    
    filename = f"{symbol}_analysis.png"
    
    mpf.plot(
        df, 
        type='candle', 
        style='charles', 
        title=f"{symbol} 15-Day Analysis (10m candles) - Signal: {signal}",
        ylabel='Price',
        addplot=ap,
        volume=True, 
        panel_ratios=(6, 2), # Price panel bigger than Sentiment panel
        figscale=1.5,
        savefig=filename
    )
    
    print(f"Chart saved to {filename}")

if __name__ == "__main__":
    main()
