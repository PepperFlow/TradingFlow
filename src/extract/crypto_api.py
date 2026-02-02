import os
import requests
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

CMC_API_KEY = os.getenv("CMC_API_KEY")
# Changed to listings/latest to get top N cryptocurrencies
API_URL = "https://pro-api.coinmarketcap.com/v1/cryptocurrency/listings/latest"

def fetch_crypto_prices(limit=100):
    """
    Fetch current prices for top N cryptocurrencies from CoinMarketCap.
    """
    if not CMC_API_KEY:
        print("Error: CMC_API_KEY not found in environment variables.")
        return None

    parameters = {
        "start": "1",
        "limit": str(limit),
        "convert": "USD"
    }
    headers = {
        "Accepts": "application/json",
        "X-CMC_PRO_API_KEY": CMC_API_KEY,
    }

    try:
        response = requests.get(API_URL, params=parameters, headers=headers)
        response.raise_for_status()
        data = response.json().get("data", [])
        
        # Process data into a list of dictionaries
        processed_data = []
        for info in data:
            processed_data.append({
                "symbol": info["symbol"],
                "name": info["name"],
                "price_usd": info["quote"]["USD"]["price"],
                "percent_change_24h": info["quote"]["USD"]["percent_change_24h"],
                "last_updated": info["quote"]["USD"]["last_updated"],
                "fetched_at": datetime.now()
            })
            
        return pd.DataFrame(processed_data)

    except Exception as e:
        print(f"API request failed: {e}")
        return None

if __name__ == "__main__":
    print("Fetching top crypto prices from CoinMarketCap...")
    df = fetch_crypto_prices(limit=10) # Fetch top 10 for testing
    if df is not None:
        print(df[['symbol', 'name', 'price_usd']])
