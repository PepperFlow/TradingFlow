select
    id,
    symbol,
    name,
    price_usd,
    percent_change_24h,
    last_updated,
    fetched_at
from {{ source('tradingflow', 'crypto_prices') }}
