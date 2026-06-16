import sys
from pathlib import Path
import csv
import pandas as pd

# Add parent directories to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

# Correct path to CSV files
csv_folder = Path(__file__).parent.parent.parent / "data" / "raw" / "csv"
csv_files = list(csv_folder.glob("*.csv"))

def read_csv_to_db():
    datasets = {}  # Initialize dictionary
    for file in csv_files:
        print(f"Reading: {file.name}")
        symbol = file.stem

        df = pd.read_csv(file)
        df["symbol"] = symbol

        datasets[symbol] = df

    return datasets

if __name__ == "__main__":
    datasets = read_csv_to_db()
    print(datasets)
    