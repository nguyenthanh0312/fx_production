# etl/load/postgres_loader.py

from psycopg2.extras import execute_values


class PostgresLoader:

    def __init__(self, conn):
        self.conn = conn

    def get_instrument_mapping(self):

        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT id, symbol
            FROM instruments
        """)

        mapping = {
            symbol: instrument_id
            for instrument_id, symbol in cursor.fetchall()
        }

        cursor.close()

        return mapping

    def get_timeframe_id(self, timeframe_name="1d"):

        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT id
            FROM timeframes
            WHERE name = %s
        """, (timeframe_name,))

        result = cursor.fetchone()

        cursor.close()

        if not result:
            raise ValueError(
                f"Timeframe '{timeframe_name}' not found"
            )

        return result[0]

    def get_source_id(self, source_name="investing"):

        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT id
            FROM sources
            WHERE name = %s
        """, (source_name,))

        result = cursor.fetchone()

        cursor.close()

        if not result:
            raise ValueError(
                f"Source '{source_name}' not found"
            )

        return result[0]

    def load_ohlc_data(
        self,
        df,
        timeframe_name="1d",
        source_name="investing"
    ):

        instrument_map = self.get_instrument_mapping()

        timeframe_id = self.get_timeframe_id(
            timeframe_name
        )

        source_id = self.get_source_id(
            source_name
        )

        records = []

        for _, row in df.iterrows():

            symbol = row["symbol"]

            if symbol not in instrument_map:
                print(
                    f"Skip symbol: {symbol}"
                )
                continue

            records.append(
                (
                    row["date"],
                    instrument_map[symbol],
                    timeframe_id,
                    source_id,
                    row["open"],
                    row["high"],
                    row["low"],
                    row["close"],
                    bool(row["is_invalid"])
                )
            )

        cursor = self.conn.cursor()

        query = """
        INSERT INTO ohlc_data
        (
            time,
            instrument_id,
            timeframe_id,
            source_id,
            open_price,
            high_price,
            low_price,
            close_price,
            is_invalid
        )
        VALUES %s
        ON CONFLICT (instrument_id, timeframe_id, time) DO UPDATE SET
            open_price = EXCLUDED.open_price,
            high_price = EXCLUDED.high_price,
            low_price = EXCLUDED.low_price,
            close_price = EXCLUDED.close_price,
            is_invalid = EXCLUDED.is_invalid,
            created_at = NOW()
        """

        execute_values(
            cursor,
            query,
            records,
            page_size=1000
        )

        self.conn.commit()

        cursor.close()

        print(
            f"Inserted {len(records)} rows"
        )