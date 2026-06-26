import sys
from pathlib import Path
import pandas as pd

# Add parent directories to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from etl.extract.mongo_reader import read_all_ohlc

def transform_df(df: pd.DataFrame) -> pd.DataFrame:
    """
    Transforms and cleans raw crawl/historic DataFrame.
    """
    df = df.copy()
    df = df.rename(columns={
        'Ngày': 'date',
        'Lần cuối': 'close',
        'Mở': 'open',
        'Cao': 'high',
        'Thấp': 'low',
        'KL': 'volume',
        '% Thay đổi': 'change_percent'
    })
    
    if 'volume' in df.columns:
        df = df.drop('volume', axis=1, errors='ignore')

    def remove_commas(s):
        if isinstance(s, str):
            return s.replace(',', '')
        return s

    cols_to_clean = ['close', 'open', 'high', 'low']
    for col in cols_to_clean:
        if col in df.columns:
            df[col] = df[col].apply(remove_commas).astype('float64')
            
    if 'change_percent' in df.columns:
        if df['change_percent'].dtype == object:
            df['change_percent'] = df['change_percent'].str.replace('%', '', regex=False).astype('float64')

    if 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'], format='%d/%m/%Y', errors='coerce')
        # Filter out rows with invalid/NaN dates
        df = df.dropna(subset=['date'])

    # Filter out rows with negative prices
    negative_price_condition = (
        (df['open'] < 0) |
        (df['high'] < 0) |
        (df['low'] < 0) |
        (df['close'] < 0)
    )
    df = df[~negative_price_condition]

    df['is_invalid'] = (
        (df['high'] < df['open']) |
        (df['high'] < df['close']) |
        (df['low'] > df['open']) |
        (df['low'] > df['close']) |
        (df['high'] < df['low'])
    ).astype(bool)

    symbol_mapping = {
        "EUR_USD": "EURUSD",
        "GBP_USD": "GBPUSD",
        "USD_JPY": "USDJPY",
        "AUD_USD": "AUDUSD",
        "USD_CAD": "USDCAD",
        "Brent_Oil": "BRENT",
        "WTI_Oil": "LONDONGAS",
        "Gold": "Gold",
        "DXY": "DXY"
    }

    df["symbol"] = df["symbol"].replace(symbol_mapping)
    # Drop duplicate records for the same symbol and date to prevent PG insertion conflicts
    df = df.drop_duplicates(subset=['symbol', 'date'], keep='last')
    return df

def clean_data():
    datasets = read_all_ohlc()
    if not datasets:
        return pd.DataFrame()
    df = pd.concat(
        datasets.values(),
        ignore_index=True
    )
    return transform_df(df)
