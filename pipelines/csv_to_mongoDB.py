import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from etl.extract.csv_reader import read_csv_to_db
from database.mongoDB.historical_ohlc_repository import insert_many

# Get datasets from CSV reader
datasets = read_csv_to_db()

for symbol, df in datasets.items():

    documents = df.to_dict("records")

    insert_many(documents)

    print(f"Saved {len(documents)} records for {symbol}")