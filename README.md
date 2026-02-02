# TradingFlow

En ETL pipeline för kryptovalutadata med interaktiv dashboard.

## Beskrivning

TradingFlow hämtar kryptovalutapriser från CoinMarketCap API, lagrar dem i PostgreSQL och visualiserar datan i en Streamlit dashboard med tekniska indikatorer.

**Teknisk stack:**
- Python 3.8+
- PostgreSQL (Docker)
- Streamlit
- dbt
- Plotly

## Funktioner

- Automatisk datahämtning från CoinMarketCap API
- PostgreSQL-databas för datalagring
- Interaktiv dashboard med:
  - Marknadsöversikt för top 100 kryptovalutor
  - Candlestick-grafer
  - Tekniska indikatorer (MA, RSI, MACD, Bollinger Bands)
  - Volymanalys
- dbt för datatransformationer
- Docker för enkel setup

## Installation

### Förutsättningar
- Python 3.8 eller senare
- Docker Desktop
- CoinMarketCap API-nyckel (gratis på https://coinmarketcap.com/api/)

### Steg för steg

1. **Klona projektet**
```bash
git clone https://github.com/dinlänk/TradingFlow.git
cd TradingFlow
```

2. **Installera dependencies**
```bash
pip install -r requirements.txt
```

3. **Konfigurera miljövariabler**

Skapa en `.env` fil i root:
```env
CMC_API_KEY=din_api_nyckel
POSTGRES_USER=user
POSTGRES_PASSWORD=password
POSTGRES_DB=tradingflow
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
```

4. **Starta PostgreSQL**
```bash
docker compose up -d
```

5. **Kör ETL-pipeline**
```bash
python run.py
```

6. **Starta dashboard**
```bash
streamlit run dashboard/app.py
```

Dashboard öppnas på `http://localhost:8501`

## Projektstruktur

```
TradingFlow/
├── dashboard/
│   └── app.py              # Streamlit dashboard
├── src/
│   ├── extract/           # API integration
│   ├── load/              # Databasladdning
│   └── etl_pipeline.py    # ETL logik
├── dbt/
│   └── models/            # SQL transformationer
├── docker-compose.yml     # PostgreSQL setup
├── requirements.txt
└── run.py                 # Huvudscript
```

## API Rate Limits

CoinMarketCap free tier: 333 anrop/dag. Projektet cachar data i PostgreSQL för att minimera API användning.

## Teknologival

- **PostgreSQL**: Relationsdatabas passar kryptovalutadata med tydlig struktur
- **Streamlit**: Snabb utveckling av interaktiva dashboards i Python
- **dbt**: Separerar datatransformationer från ETL kod
- **Docker**: Portabel utvecklingsmiljö
- **Plotly**: Interaktiva grafer

