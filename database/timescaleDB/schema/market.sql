CREATE TABLE market_quotes (
    time TIMESTAMPTZ NOT NULL,

    instrument_id UUID NOT NULL REFERENCES instruments(id),

    source_id UUID NOT NULL REFERENCES sources(id),

    bid_price numeric(12,6),

    ask_price numeric(12,6),

    high_price numeric(12,6),

    low_price numeric(12,6),

    last_price numeric(12,6),

    price_change numeric(12,6),

    change_percent numeric(12,6),

    created_at TIMESTAMPTZ DEFAULT NOW(),

    PRIMARY KEY (
        instrument_id,
        time
    )
);

SELECT create_hypertable(
    'market_quotes',
    'time',
    if_not_exists => TRUE
);

CREATE INDEX idx_market_quotes_time
ON market_quotes (
    instrument_id,
    time DESC
);