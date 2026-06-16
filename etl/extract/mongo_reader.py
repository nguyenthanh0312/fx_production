# etl/extract/mongo_reader.py
import sys
from pathlib import Path
import pandas as pd

# Add parent directories to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from database.mongoDB.historical_ohlc_repository import find_all


def read_all_ohlc():

    records = list(find_all())

    if not records:
        return {}

    df = pd.DataFrame(records)

    if "_id" in df.columns:
        df.drop(columns=["_id"], inplace=True)

    datasets = {}

    for symbol, group in df.groupby("symbol"):
        datasets[symbol] = group.reset_index(drop=True)

    return datasets
if __name__ == "__main__":
    datasets = read_all_ohlc()
    print(datasets)