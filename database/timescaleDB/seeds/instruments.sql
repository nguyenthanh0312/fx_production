INSERT INTO instruments (
    symbol,
    name,
    asset_type_id,
    base_currency,
    quote_currency,
    unit,
    tick_size
)
VALUES

(
    'EURUSD',
    'Euro / US Dollar',
    (SELECT id FROM asset_types WHERE name='forex'),
    'EUR',
    'USD',
    'currency_pair',
    0.00001
),

(
    'GBPUSD',
    'British Pound / US Dollar',
    (SELECT id FROM asset_types WHERE name='forex'),
    'GBP',
    'USD',
    'currency_pair',
    0.00001
),

(
    'USDJPY',
    'US Dollar / Japanese Yen',
    (SELECT id FROM asset_types WHERE name='forex'),
    'USD',
    'JPY',
    'currency_pair',
    0.001
),

(
    'AUDUSD',
    'Australian Dollar / US Dollar',
    (SELECT id FROM asset_types WHERE name='forex'),
    'AUD',
    'USD',
    'currency_pair',
    0.00001
),

(
    'USDCAD',
    'US Dollar / Canadian Dollar',
    (SELECT id FROM asset_types WHERE name='forex'),
    'USD',
    'CAD',
    'currency_pair',
    0.00001
),

(
    'Gold',
    'Vàng',
    (SELECT id FROM asset_types WHERE name='commodity'),
    'XAU',
    'USD',
    'ounce',
    0.01
),

(
    'BRENT',
    'Dầu Brent',
    (SELECT id FROM asset_types WHERE name='commodity'),
    'USD',
    'USD',
    'barrel',
    0.01
),

(
    'LONDONGAS',
    'Dầu khí London',
    (SELECT id FROM asset_types WHERE name='commodity'),
    'USD',
    'USD',
    'metric_ton',
    0.01
),

(
    'DXY',
    'US Dollar Index',
    (SELECT id FROM asset_types WHERE name='index'),
    'USD',
    NULL,
    'index_point',
    0.01
);