import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from etl.transform.cleaning import clean_data
from etl.load.postgres_loader import PostgresLoader
from database.connections.timescaleDB import conn

def run_pipeline():
    """
    ETL Pipeline:
    Extracts all raw OHLC data from MongoDB, cleans/transforms it,
    and loads it into TimescaleDB.
    """
    print("[Pipeline] 🚀 Starting OHLC ETL Pipeline: MongoDB -> TimescaleDB...")
    try:
        # Step 1: Clean and transform the raw data from MongoDB
        cleaned_df = clean_data()
        if cleaned_df.empty:
            print("[Pipeline] ⚠️ No data found in MongoDB or data cleaning returned empty DataFrame.")
            return 0
            
        print(f"[Pipeline] Cleaned and transformed {len(cleaned_df)} records.")

        # Step 2: Load the cleaned data into TimescaleDB
        loader = PostgresLoader(conn)
        loader.load_ohlc_data(cleaned_df)
        print(f"[Pipeline] ✅ Successfully synced {len(cleaned_df)} records into TimescaleDB.")
        return len(cleaned_df)
        
    except Exception as e:
        print(f"[Pipeline] ❌ ETL pipeline execution failed: {e}")
        raise e

if __name__ == "__main__":
    run_pipeline()
