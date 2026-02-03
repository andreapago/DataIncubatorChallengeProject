import yfinance as yf
import requests
import pandas as pd
import praw
import os
from datetime import datetime, timedelta

class DataFeed:
    def __init__(self):
        self.session = requests.Session()
        # Initialize PRAW if credentials exist
        self.reddit = None
        client_id = os.environ.get("REDDIT_CLIENT_ID")
        client_secret = os.environ.get("REDDIT_CLIENT_SECRET")
        user_agent = "StockSentimentBot/1.0"
        
        if client_id and client_secret:
            try:
                self.reddit = praw.Reddit(
                    client_id=client_id,
                    client_secret=client_secret,
                    user_agent=user_agent
                )
                print("Reddit API initialized.")
            except Exception as e:
                print(f"Failed to initialize Reddit API: {e}")

    def get_stock_price(self, symbol, period="1d", interval="1m", start=None, end=None):
        """
        Fetches stock price data using yfinance.
        """
        print(f"Fetching price data for {symbol}...")
        try:
            ticker = yf.Ticker(symbol)
            if start:
                 df = ticker.history(start=start, end=end, interval=interval)
            else:
                 df = ticker.history(period=period, interval=interval)
                 
            if df.empty:
                print(f"Warning: No price data found for {symbol}")
                return pd.DataFrame()
            return df
        except Exception as e:
            print(f"Error fetching price for {symbol}: {e}")
            return pd.DataFrame()

    def get_reddit_sentiment(self, symbol):
        """
        Fetches recent mentions from Reddit.
        """
        if not self.reddit:
            print("Reddit API not configured (REDDIT_CLIENT_ID/SECRET missing).")
            return self._get_mock_messages()
            
        print(f"Fetching Reddit posts for {symbol}...")
        messages = []
        try:
            # Search in relevant subreddits
            subreddits = self.reddit.subreddit("stocks+investing+wallstreetbets+stockmarket")
            
            # Search for the symbol (e.g., $AAPL or just AAPL)
            query = f"{symbol}"
            
            # Fetch recent posts (limit 50 to avoid hitting limits too hard)
            for submission in subreddits.search(query, sort='new', time_filter='week', limit=50):
                # Ensure we only get posts from the relevant timeframe if needed?
                # PRAW time_filter='week' is good enough for our 5-day window.
                
                # We use the title + selftext for sentiment
                text = f"{submission.title} {submission.selftext}"
                created_utc = datetime.utcfromtimestamp(submission.created_utc)
                
                messages.append({
                    "body": text,
                    "created_at": created_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
                })
                
            print(f"Found {len(messages)} Reddit posts.")
            return messages
            
        except Exception as e:
            print(f"Error fetching Reddit data: {e}")
            return self._get_mock_messages()

    def _get_mock_messages(self):
        print("Falling back to mock data for demonstration purposes.")
        now = datetime.utcnow()
        mock_messages = []
        for i in range(10):
            t = now - timedelta(minutes=i*10)
            mock_messages.append({
                "body": "This stock is going up! Bullish",
                "created_at": t.strftime("%Y-%m-%dT%H:%M:%SZ")
            })
        return mock_messages

    def get_dow_jones_symbols(self):
        return [
            "AAPL", "MSFT", "JPM", "V", "RTX", "PG", "GS", "NKE", "DIS", "AXP",
            "HD", "INTC", "WMT", "IBM", "MRK", "UNH", "KO", "CAT", "TRV", "JNJ",
            "CVX", "MCD", "VZ", "CSCO", "BA", "MMM", "DOW", "AMGN", "HON", "CRM"
        ]
