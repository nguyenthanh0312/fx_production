CREATE TABLE macro_indicators (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    country_id UUID REFERENCES countries(id),

    code VARCHAR(50) UNIQUE NOT NULL,

    name VARCHAR(100) NOT NULL,

    category VARCHAR(50),

    unit VARCHAR(50),

    frequency VARCHAR(50),

    is_active BOOLEAN DEFAULT TRUE,

    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE macro_indicator_data (
    time TIMESTAMPTZ NOT NULL,

    indicator_id UUID NOT NULL REFERENCES macro_indicators(id),

    source_id UUID NOT NULL REFERENCES sources(id),

    actual_value numeric(12,6),

    forecast_value numeric(12,6),

    previous_value numeric(12,6),

    created_at TIMESTAMPTZ DEFAULT NOW(),

    PRIMARY KEY (
        indicator_id,
        time
    )
);

SELECT create_hypertable(
    'macro_indicator_data',
    'time',
    if_not_exists => TRUE
);

CREATE INDEX idx_macro_time
ON macro_indicator_data (
    indicator_id,
    time DESC
);