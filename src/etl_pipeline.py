import time
from src.extract.crypto_api import fetch_crypto_prices
from src.extract.forex_api import fetch_exchange_rates
from src.load.db_loader import load_data

def run_etl():
    print("Starting ETL Pipeline...")
    
    print("\n--- Processing Crypto Data ---")
    crypto_df = fetch_crypto_prices()
    if crypto_df is not None:
        load_data(crypto_df, 'crypto_prices')
    else:
        print("Failed to fetch crypto data.")

    print("\n--- Processing Forex Data ---")
    forex_df = fetch_exchange_rates()
    if forex_df is not None:
        load_data(forex_df, 'exchange_rates')
    else:
        print("Failed to fetch forex data.")
        
    print("\nETL Pipeline completed.")

if __name__ == "__main__":
    run_etl()

