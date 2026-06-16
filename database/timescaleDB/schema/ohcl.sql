CREATE TABLE ohlc_data (
    time TIMESTAMPTZ NOT NULL,

    instrument_id UUID NOT NULL REFERENCES instruments(id),

    timeframe_id UUID NOT NULL REFERENCES timeframes(id),

    source_id UUID NOT NULL REFERENCES sources(id),

    open_price numeric(12,6),

    high_price numeric(12,6),

    low_price numeric(12,6),

    close_price numeric(12,6),

    created_at TIMESTAMPTZ DEFAULT NOW(),

    PRIMARY KEY (
        instrument_id,
        timeframe_id,
        time
    )
);

SELECT create_hypertable(
    'ohlc_data',
    'time',
    if_not_exists => TRUE
);

CREATE INDEX idx_ohlc_time
ON ohlc_data (
    instrument_id,
    timeframe_id,
    time DESC
);