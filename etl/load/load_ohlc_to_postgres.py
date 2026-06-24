import sys
import pandas as pd
from pathlib import Path

# Add project root to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from database.connections.timescaleDB import conn
from etl.transform.cleaning import transform_df
from etl.load.postgres_loader import PostgresLoader

def run_etl_for_ohlc_data(raw_data: list):
    """
    Runs the ETL pipeline for a list of raw OHLC records:
    1. Converts list of dicts to DataFrame.
    2. Cleans and transforms the DataFrame.
    3. Loads the data to TimescaleDB (with upsert/conflict resolution).
    """
    if not raw_data:
        print("No raw data to process.")
        return 0

    df = pd.DataFrame(raw_data)
    
    # 2. Transform
    cleaned_df = transform_df(df)
    
    if cleaned_df.empty:
        print("No data left after transformation/cleaning.")
        return 0

    # 3. Load
    loader = PostgresLoader(conn)
    loader.load_ohlc_data(cleaned_df)
    
    return len(cleaned_df)
