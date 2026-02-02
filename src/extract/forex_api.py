import requests
import pandas as pd
from datetime import datetime

def fetch_exchange_rates(base_currency="USD", target_currencies=["SEK", "EUR", "GBP"]):
    """
    Fetch exchange rates from ExchangeRate-API.
    """
    url = f"https://api.exchangerate-api.com/v4/latest/{base_currency}"
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        rates = data.get("rates", {})
        
        # Filter for target currencies
        filtered_rates = []
        for curr in target_currencies:
            if curr in rates:
                filtered_rates.append({
                    "base_currency": base_currency,
                    "target_currency": curr,
                    "rate": rates[curr],
                    "fetched_at": datetime.now()
                })
                
        return pd.DataFrame(filtered_rates)

    except Exception as e:
        print(f"Failed to obtain exchange rate: {e}")
        return None

if __name__ == "__main__":
    print("Fetching exchange rates...")
    df = fetch_exchange_rates()
    if df is not None:
        print(df)
