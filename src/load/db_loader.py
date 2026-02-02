import os
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv

load_dotenv()

# Database credentials
DB_HOST = os.getenv("POSTGRES_HOST", "localhost")
DB_NAME = os.getenv("POSTGRES_DB", "tradingflow")
DB_USER = os.getenv("POSTGRES_USER", "user")
DB_PASS = os.getenv("POSTGRES_PASSWORD", "password")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")

def get_db_engine():
    """Create SQLAlchemy engine."""
    db_url = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    return create_engine(db_url)

def load_data(df, table_name):
    """
    Load DataFrame into PostgreSQL table.
    Appends data to existing table.
    """
    if df is None or df.empty:
        print(f"No data to load for {table_name}")
        return

    try:
        engine = get_db_engine()
        # 'append' adds new rows. 'if_exists' can also be 'replace' or 'fail'
        df.to_sql(table_name, engine, if_exists='append', index=False)
        print(f"Successfully loaded {len(df)} rows into {table_name}")
    except Exception as e:
        print(f"Error loading data into {table_name}: {e}")

if __name__ == "__main__":
    print("This module is intended to be imported.")
