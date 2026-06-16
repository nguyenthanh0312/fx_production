from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
import sys
from pathlib import Path
from datetime import date

# Add parent directories to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from core.database import get_db

router = APIRouter(prefix="/market", tags=["Market"])

@router.get("/symbols")
def get_symbols(db: Session = Depends(get_db)):

    query = text("""
        SELECT id, symbol
        FROM instruments
        ORDER BY symbol
    """)

    result = db.execute(query)

    return [
        {
            "id": row.id,
            "symbol": row.symbol
        }
        for row in result
    ]

@router.get("/all")
def get_all_history(
    limit: int = 1000,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    query = text("""
        SELECT
            md.time,
            md.open_price,
            md.high_price,
            md.low_price,
            md.close_price,
            i.symbol
        FROM ohlc_data md
        JOIN instruments i
            ON md.instrument_id = i.id
        ORDER BY md.time ASC
        LIMIT :limit
        OFFSET :offset
    """)

    result = db.execute(
        query,
        {
            "limit": limit,
            "offset": offset
        }
    )

    return [dict(row._mapping) for row in result]

@router.get("/{symbol}/history")
def get_symbol_history(
    symbol: str,
    limit: int = 1000,
    db: Session = Depends(get_db)
):

    query = text("""
        SELECT
            md.time,
            md.open_price,
            md.high_price,
            md.low_price,
            md.close_price
        FROM ohlc_data md
        JOIN instruments i
            ON md.instrument_id = i.id
        WHERE i.symbol = :symbol
        ORDER BY md.time DESC
        LIMIT :limit
    """)

    result = db.execute(
        query,
        {
            "symbol": symbol,
            "limit": limit
        }
    )

    return [dict(row._mapping) for row in result]

    from datetime import date

@router.get("/{symbol}")
def get_symbol_data(
    symbol: str,
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db)
):

    query = text("""
        SELECT
            md.time,
            md.open_price,
            md.high_price,
            md.low_price,
            md.close_price
        FROM ohlc_data md
        JOIN instruments i
            ON md.instrument_id=i.id
        WHERE i.symbol=:symbol
        AND md.time BETWEEN :start_date
                        AND :end_date
        ORDER BY md.time
    """)

    result = db.execute(
        query,
        {
            "symbol": symbol,
            "start_date": start_date,
            "end_date": end_date
        }
    )

    return [dict(row._mapping) for row in result]

