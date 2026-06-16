import sys
from pathlib import Path
import pandas as pd

# Add parent directories to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


from database.connections.timescaleDB import conn
from etl.load.postgres_loader import PostgresLoader

# DataFrame đã clean
from etl.transform.cleaning import clean_data
df = clean_data()
loader = PostgresLoader(conn)

loader.load_ohlc_data(df)

print("Load completed")