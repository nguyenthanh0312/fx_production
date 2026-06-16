import sys
from pathlib import Path
import pandas as pd

# Add parent directories to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from etl.extract.mongo_reader import read_all_ohlc

def clean_data():
    datasets = read_all_ohlc()
    #df = pd.DataFrame([df])
    df = pd.concat(
        datasets.values(),
        ignore_index=True
    )
    df = df.rename(columns={
                'Ngày': 'date',
                'Lần cuối': 'close',
                'Mở': 'open',
                'Cao': 'high',
                'Thấp': 'low',
                'KL': 'volume',
                '% Thay đổi': 'change_percent'
            })
    df = df.drop('volume', axis=1)

    def remove_commas(s):
        if isinstance(s, str):
            return s.replace(',', '')
        return s

    map = ['close', 'open', 'high', 'low']
    for m in map:
        df[m] = df[m].apply(remove_commas).astype('float64')
    df['change_percent'] = df['change_percent'].str.replace('%', '').astype('float64')
    df['date'] = pd.to_datetime(df['date'], format='%d/%m/%Y')

    negative_price_condition = (
        (df['open'] < 0) |
        (df['high'] < 0) |
        (df['low'] < 0) |
        (df['close'] < 0)
    )

    # Filter out rows that meet this new negative price condition
    df = df[~negative_price_condition]

    invalid = df[
        (df["high"] < df["open"]) |
        (df["high"] < df["close"]) |
        (df["low"] > df["open"]) |
        (df["low"] > df["close"]) |
        (df["high"] < df["low"])
    ]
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
    return df
# Display the DataFrame with the new 'is_invalid' column
