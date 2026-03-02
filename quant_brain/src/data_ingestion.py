import yfinance as yf
import pandas as pd
import time
from typing import List

class MarketIngestionFeed:
    def __init__(self, tickers: List[str]):
        self.tickers = tickers
        print(f"[INGESTION] Initializing live feed for {len(tickers)} assets...")

    def fetch_historical_training_data(self, days: int = 7) -> pd.DataFrame:
        """
        Pulls massive amounts of historical 1-minute data to train the XGBoost model.
        """
        print(f"[INGESTION] Downloading {days} days of historical 1m ticks...")
        
        # Download data as a massive batch
        data = yf.download(
            tickers=" ".join(self.tickers),
            period=f"{days}d",
            interval="1m",
            group_by='ticker',
            auto_adjust=True,
            threads=True
        )
        
        return data

    def poll_live_market(self, symbol: str) -> float:
        """
        A fallback polling mechanism if WebSockets are unavailable.
        WARNING: Polling REST APIs is too slow for true HFT, but acceptable for algo-trading testing.
        """
        try:
            ticker = yf.Ticker(symbol)
            # Fetch the absolute latest market price
            live_price = ticker.history(period="1d", interval="1m")['Close'].iloc[-1]
            return float(live_price)
        except Exception as e:
            print(f"[NETWORK ERROR] Failed to fetch live tick for {symbol}: {e}")
            return 0.0

if __name__ == "__main__":
    # Test the ingestion engine
    feed = MarketIngestionFeed(["ZOMATO.NS", "ITC.NS", "RELIANCE.NS"])
    historical_df = feed.fetch_historical_training_data(days=2)
    print("Historical Data Shape:", historical_df.shape)
    print("Live Reliance Price:", feed.poll_live_market("RELIANCE.NS"))