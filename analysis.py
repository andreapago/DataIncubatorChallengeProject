import pandas as pd
import numpy as np
from sentiment import SentimentEngine

class MarketAnalyzer:
    def __init__(self):
        self.sentiment_engine = SentimentEngine()

    def process_signals(self, price_df, messages):
        """
        Aligns sentiment data with price data and generates trading signals.
        """
        if price_df.empty:
             return pd.DataFrame(), "NEUTRAL"

        if not messages:
             print("No messages to analyze. Returning Price with Neutral sentiment.")
             # Return price df with 0 score
             price_df['score'] = 0.0
             price_df['sentiment_ma'] = 0.0
             return price_df, "NEUTRAL"

        # 1. Process Messages into a DataFrame
        sentiments = []
        for msg in messages:
            try:
                # StockTwits timestamp format: "2024-05-20T14:30:00Z"
                ts = pd.to_datetime(msg['created_at'])
                score = self.sentiment_engine.get_score(msg['body'])
                sentiments.append({'timestamp': ts, 'score': score})
            except Exception as e:
                continue
        
        if not sentiments:
            return price_df, "NEUTRAL"

        sentiment_df = pd.DataFrame(sentiments)
        sentiment_df.set_index('timestamp', inplace=True)
        
        # Resample sentiment to align with price interval (e.g., 1 min)
        # Using mean score for the interval
        sentiment_resampled = sentiment_df.resample('1min').mean().fillna(0) # 1min is lowercase in older pandas, '1T' or '1min' works. '1min' is deprecated in newer, '1min' -> '1min'. Let's use '1min' 

        # 2. Merge with Price Data
        # Ensure price_df index is timezone-aware and matches UTC if needed, or vice-versa
        if price_df.index.tz is None:
             # Assume UTC if no TZ
            price_df.index = price_df.index.tz_localize('UTC')
        else:
            price_df.index = price_df.index.tz_convert('UTC')

        merged_df = price_df.join(sentiment_resampled, how='left')
        
        # Fill NaN sentiment with 0 (neutral) or forward fill? 
        # For social media, lack of volume often means neutral/no-change.
        merged_df['score'] = merged_df['score'].fillna(0)

        # 3. Calculate Signal
        # Simple Logic: 
        # - Rolling Correlation between Price and Sentiment? 
        # - Or just Sentiment Momentum?
        # Let's try a simple Sentiment Threshold Signal
        
        # Smoothing sentiment
        merged_df['sentiment_ma'] = merged_df['score'].rolling(window=5).mean()
        
        # Calculate Signal
        # If sentiment is very positive (> 0.2) -> LONG
        # If sentiment is very negative (< -0.2) -> SHORT
        # Else -> NEUTRAL
        
        latest_sentiment = merged_df['sentiment_ma'].iloc[-1]
        
        signal = "NEUTRAL"
        if latest_sentiment > 0.15:
            signal = "LONG"
        elif latest_sentiment < -0.15:
            signal = "SHORT"
            
        return merged_df, signal

    def calculate_correlation(self, df):
        """
        Calculates correlation between price close and sentiment score.
        """
        if 'Close' in df.columns and 'score' in df.columns:
            return df['Close'].corr(df['score'])
        return 0.0
