CREATE EXTENSION IF NOT EXISTS timescaledb;
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE countries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    country_code VARCHAR(10) UNIQUE,
    country_name VARCHAR(100),

    currency_code VARCHAR(10),

    timezone VARCHAR(100),

    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE asset_types (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    name VARCHAR(50) UNIQUE NOT NULL,

    description TEXT,

    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE instruments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    symbol VARCHAR(20) UNIQUE NOT NULL,

    name VARCHAR(100),

    asset_type_id UUID REFERENCES asset_types(id),

    country_id UUID REFERENCES countries(id),

    base_currency VARCHAR(10),
    quote_currency VARCHAR(10),

    unit VARCHAR(50),

    tick_size numeric(12,6),

    is_active BOOLEAN DEFAULT TRUE,

    created_at TIMESTAMPTZ DEFAULT NOW(),

    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE timeframes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    name VARCHAR(20) UNIQUE NOT NULL,

    duration_seconds INTEGER NOT NULL,

    description TEXT
);

CREATE TABLE sources (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    name VARCHAR(100) UNIQUE NOT NULL,

    base_url TEXT,

    update_frequency VARCHAR(50),

    api_type VARCHAR(50),

    is_active BOOLEAN DEFAULT TRUE,

    created_at TIMESTAMPTZ DEFAULT NOW()
);