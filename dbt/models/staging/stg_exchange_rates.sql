select
    id,
    base_currency,
    target_currency,
    rate,
    fetched_at
from {{ source('tradingflow', 'exchange_rates') }}
