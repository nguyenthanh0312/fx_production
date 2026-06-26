import sys
import pandas as pd
from pathlib import Path
from datetime import datetime

# Add project root to path for imports
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from database.connections.timescaleDB import conn

def clean_price(val):
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return float(val)
    # Remove commas, %, spaces
    s = str(val).replace(",", "").replace("%", "").strip()
    if s == "" or s == "-":
        return None
    try:
        return float(s)
    except ValueError:
        return None

def run_market_quotes_etl(raw_data):
    """
    ETL pipeline for real-time market quotes:
    1. Standardizes raw data from crawl_fx, crawl_dxy, crawl_gold, crawl_oil.
    2. Maps symbols to instruments.
    3. Loads into market_quotes table in TimescaleDB.
    """
    if not raw_data:
        print("[Quotes ETL] No data passed to ETL.")
        return 0
        
    # Standardize single dict (e.g. from crawl_dxy) to list of dicts
    if isinstance(raw_data, dict):
        raw_data = [raw_data]
        
    # Get instrument mapping
    cursor = conn.cursor()
    cursor.execute("SELECT id, symbol FROM instruments")
    instrument_map = {symbol: inst_id for inst_id, symbol in cursor.fetchall()}
    
    # Get source mapping
    cursor.execute("SELECT id, name FROM sources")
    source_map = {name: src_id for src_id, name in cursor.fetchall()}
    
    # Use 'investing' source, fallback to first available
    investing_source_id = source_map.get("investing")
    if not investing_source_id and source_map:
        investing_source_id = list(source_map.values())[0]
        
    symbol_mapping = {
        "EURUSD": "EURUSD",
        "GBPUSD": "GBPUSD",
        "USDJPY": "USDJPY",
        "AUDUSD": "AUDUSD",
        "USDCAD": "USDCAD",
        "EUR_USD": "EURUSD",
        "GBP_USD": "GBPUSD",
        "USD_JPY": "USDJPY",
        "AUD_USD": "AUDUSD",
        "USD_CAD": "USDCAD",
        "Gold": "Gold",
        "Vàng": "Gold",
        "Brent_Oil": "BRENT",
        "Dầu Brent": "BRENT",
        "WTI_Oil": "LONDONGAS",
        "Dầu Thô WTI": "LONDONGAS",
        "DXY": "DXY"
    }

    records = []
    for item in raw_data:
        raw_symbol = item.get("symbol")
        if not raw_symbol:
            continue
            
        # Clean symbol name
        symbol = symbol_mapping.get(raw_symbol.strip(), raw_symbol.strip().replace("/", ""))
        
        # Get instrument_id
        inst_id = instrument_map.get(symbol)
        if not inst_id:
            print(f"[Quotes ETL] Skip unknown symbol: {raw_symbol} -> {symbol}")
            continue
            
        # Parse time
        time_str = item.get("timestamp") or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            parsed_time = pd.to_datetime(time_str)
        except Exception:
            parsed_time = datetime.now()
            
        # Extract and clean price fields
        bid = clean_price(item.get("bid"))
        ask = clean_price(item.get("ask") or item.get("price")) # Gold/Oil uses ask, DXY uses price
        high = clean_price(item.get("high"))
        low = clean_price(item.get("low"))
        last = clean_price(item.get("price") or item.get("last"))
        
        # Fallback values
        if last is None:
            if bid is not None and ask is not None:
                last = (bid + ask) / 2
            elif ask is not None:
                last = ask
            elif bid is not None:
                last = bid
                
        if bid is None and last is not None:
            bid = last
        if ask is None and last is not None:
            ask = last
            
        change = clean_price(item.get("change"))
        # Parse change rate (e.g. "+0.15%" -> 0.15)
        change_pct = clean_price(item.get("change_rate") or item.get("change"))
        
        records.append((
            parsed_time,
            inst_id,
            investing_source_id,
            bid,
            ask,
            high,
            low,
            last,
            change,
            change_pct
        ))

    if not records:
        print("[Quotes ETL] No valid records mapped for TimescaleDB.")
        return 0
        
    # Insert with ON CONFLICT DO UPDATE
    cursor = conn.cursor()
    query = """
    INSERT INTO market_quotes
    (
        time,
        instrument_id,
        source_id,
        bid_price,
        ask_price,
        high_price,
        low_price,
        last_price,
        price_change,
        change_percent
    )
    VALUES %s
    ON CONFLICT (instrument_id, time) DO UPDATE SET
        bid_price = EXCLUDED.bid_price,
        ask_price = EXCLUDED.ask_price,
        high_price = EXCLUDED.high_price,
        low_price = EXCLUDED.low_price,
        last_price = EXCLUDED.last_price,
        price_change = EXCLUDED.price_change,
        change_percent = EXCLUDED.change_percent,
        created_at = NOW()
    """
    
    from psycopg2.extras import execute_values
    execute_values(cursor, query, records, page_size=1000)
    conn.commit()
    cursor.close()
    
    print(f"[Quotes ETL] Loaded {len(records)} records into TimescaleDB market_quotes table.")
    return len(records)
