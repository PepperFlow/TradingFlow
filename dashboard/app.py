import streamlit as st
import pandas as pd
import psycopg2
import time
import plotly.graph_objects as go
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="TradingFlow Dashboard",
    page_icon="chart",
    layout="wide"
)

st.markdown("""
<style>
    .stApp { background-color: #0e1117; }
    #MainMenu, footer, header {visibility: hidden;}
    .stMarkdown, p, span, label, h1, h2, h3 { color: #fafafa !important; }
    [data-testid="stMetricLabel"] { color: #8b8b8b !important; }
    [data-testid="stMetricValue"] { color: #fafafa !important; font-size: 1.5rem !important; font-weight: 600 !important; }
    .stSelectbox > div > div { background-color: #262730; border-color: #4a4a5a; }
</style>
""", unsafe_allow_html=True)

DB_HOST = os.getenv("POSTGRES_HOST", "localhost")
DB_NAME = os.getenv("POSTGRES_DB", "tradingflow")
DB_USER = os.getenv("POSTGRES_USER", "user")
DB_PASS = os.getenv("POSTGRES_PASSWORD", "password")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")

def get_db_connection():
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
        port=DB_PORT
    )

@st.cache_data(ttl=300)
def get_crypto_data():
    """Fetch latest crypto data from PostgreSQL."""
    try:
        conn = get_db_connection()
        query = """
            WITH latest_rows AS (
                SELECT *
                FROM crypto_prices
                ORDER BY fetched_at DESC
                LIMIT 100
            )
            SELECT symbol, name, price_usd, percent_change_24h, last_updated, fetched_at
            FROM latest_rows
            ORDER BY price_usd DESC
            LIMIT 10
        """
        df = pd.read_sql(query, conn)
        conn.close()
        
        return df
    except Exception as e:
        st.error(f"Database error: {e}")
        return None

@st.cache_data(ttl=600)
def get_historical_crypto_data(symbol, days=90):
    """Simulate historical data from latest prices."""
    try:
        conn = get_db_connection()
        query = f"""
            SELECT price_usd, fetched_at
            FROM crypto_prices
            WHERE symbol = '{symbol}'
            ORDER BY fetched_at DESC
            LIMIT 100
        """
        df = pd.read_sql(query, conn)
        conn.close()
        
        if df.empty:
            return None
            
        current_price = df['price_usd'].iloc[0]
        dates = pd.date_range(end=datetime.now(), periods=days, freq='D')
        
        import numpy as np
        np.random.seed(42)
        price_volatility = 0.02
        prices = []
        price = float(current_price)
        
        for _ in range(days):
            change = np.random.randn() * price_volatility
            price = price * (1 + change)
            prices.append(price)
        
        hist_df = pd.DataFrame({
            'timestamp': dates,
            'close': prices
        })
        
        hist_df['open'] = hist_df['close'].shift(1).fillna(hist_df['close'])
        hist_df['high'] = hist_df[['open', 'close']].max(axis=1) * 1.01
        hist_df['low'] = hist_df[['open', 'close']].min(axis=1) * 0.99
        
        # Generate volume data (simulated based on price volatility)
        hist_df['volume'] = np.abs(np.random.randn(len(hist_df))) * current_price * 1000000
        
        hist_df.set_index('timestamp', inplace=True)
        
        return hist_df
        
    except Exception as e:
        st.error(f"Error: {e}")
        return None

st.title("TradingFlow Crypto Dashboard")
st.caption("Data from PostgreSQL (CoinMarketCap API)")

crypto_df = get_crypto_data()

if crypto_df is None or crypto_df.empty:
    st.error("No data available. Please run: python run.py")
    st.stop()

st.subheader("Market Overview")

num_cols = 2
rows = len(crypto_df) // num_cols + (len(crypto_df) % num_cols > 0)

for row in range(rows):
    cols = st.columns(num_cols)
    for col_idx in range(num_cols):
        idx = row * num_cols + col_idx
        if idx < len(crypto_df):
            coin = crypto_df.iloc[idx]
            
            with cols[col_idx]:
                price = float(coin['price_usd'])
                change_24h = float(coin['percent_change_24h'])
                
                color = '#089981' if change_24h >= 0 else '#f23645'
                arrow = '+' if change_24h >= 0 else '-'
                
                st.markdown(f"""
                <div style='background-color: #1e1e1e; padding: 15px; border-radius: 8px; margin-bottom: 10px;'>
                    <div style='display: flex; justify-content: space-between; align-items: center;'>
                        <div>
                            <h3 style='margin: 0; color: #fafafa; font-size: 18px;'>{coin['symbol']}</h3>
                            <p style='margin: 0; color: #8b8b8b; font-size: 12px;'>{coin['name']}</p>
                        </div>
                        <div style='text-align: right;'>
                            <p style='margin: 0; color: #fafafa; font-size: 20px; font-weight: 600;'>${price:,.2f}</p>
                            <p style='margin: 0; color: {color}; font-size: 14px;'>{arrow} {abs(change_24h):.2f}%</p>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

st.markdown("---")
st.subheader("Detailed View")

available_symbols = crypto_df['symbol'].tolist()


col_select, col_days = st.columns([2, 1])

with col_select:
    selected_symbol = st.selectbox(
        "Select Asset",
        available_symbols,
        index=0
    )

with col_days:
    days = st.selectbox(
        "Candlestick Period",
        [7, 14, 30, 90, 180, 365],
        index=2,
        format_func=lambda x: f"{x} days"
    )

selected_coin = crypto_df[crypto_df['symbol'] == selected_symbol].iloc[0]

st.subheader(f"Data for {selected_symbol}")

current_price = float(selected_coin['price_usd'])
percent_change = float(selected_coin['percent_change_24h'])

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="Current Price", 
        value=f"${current_price:,.2f}",
        delta=f"{percent_change:.2f}%"
    )

with col2:
    st.metric(label="Name", value=selected_coin['name'])

with col3:
    last_updated = selected_coin['last_updated']
    if isinstance(last_updated, str):
        last_updated = pd.to_datetime(last_updated)
    st.metric(label="Last Updated", value=last_updated.strftime('%Y-%m-%d %H:%M'))

with col4:
    data_age = datetime.now() - pd.to_datetime(selected_coin['fetched_at'])
    st.metric(label="Data Age", value=f"{int(data_age.total_seconds()/60)} min ago")

with st.spinner("Loading historical data..."):
    ohlc_data = get_historical_crypto_data(selected_symbol, days)

if ohlc_data is None or ohlc_data.empty:
    st.warning("No historical data available")
    st.stop()

st.subheader("Candlestick Chart")

st.markdown("**Tekniska indikatorer:**")
col_ind1, col_ind2, col_ind3, col_ind4, col_ind5, col_ind6 = st.columns(6)
with col_ind1:
    show_ma = st.checkbox("Moving Averages (20, 50)", value=False)
with col_ind2:
    show_rsi = st.checkbox("RSI (14)", value=False)
with col_ind3:
    show_macd = st.checkbox("MACD", value=False)
with col_ind4:
    show_bb = st.checkbox("Bollinger Bands", value=False)
with col_ind5:
    show_stoch = st.checkbox("Stochastic", value=False)
with col_ind6:
    show_vwap = st.checkbox("VWAP", value=False)

st.markdown("**Avancerade indikatorer:**")
col_adv1, col_adv2, col_adv3 = st.columns(3)
with col_adv1:
    show_atr = st.checkbox("ATR (Volatilitet)", value=False)
with col_adv2:
    show_adx = st.checkbox("ADX (Trend Styrka)", value=False)
with col_adv3:
    show_obv = st.checkbox("OBV (Volume)", value=False)

if show_ma:
    ohlc_data['MA_20'] = ohlc_data['close'].rolling(window=20).mean()
    ohlc_data['MA_50'] = ohlc_data['close'].rolling(window=50).mean()

if show_vwap:
    # VWAP = Cumulative(Price * Volume) / Cumulative(Volume)
    # Typical Price = (High + Low + Close) / 3
    ohlc_data['Typical_Price'] = (ohlc_data['high'] + ohlc_data['low'] + ohlc_data['close']) / 3
    ohlc_data['TP_Volume'] = ohlc_data['Typical_Price'] * ohlc_data['volume']
    ohlc_data['VWAP'] = ohlc_data['TP_Volume'].cumsum() / ohlc_data['volume'].cumsum()

if show_rsi:
    delta = ohlc_data['close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    ohlc_data['RSI'] = 100 - (100 / (1 + rs))

if show_macd:
    exp1 = ohlc_data['close'].ewm(span=12, adjust=False).mean()
    exp2 = ohlc_data['close'].ewm(span=26, adjust=False).mean()
    ohlc_data['MACD'] = exp1 - exp2
    ohlc_data['Signal'] = ohlc_data['MACD'].ewm(span=9, adjust=False).mean()

if show_bb:
    ohlc_data['BB_Middle'] = ohlc_data['close'].rolling(window=20).mean()
    bb_std = ohlc_data['close'].rolling(window=20).std()
    ohlc_data['BB_Upper'] = ohlc_data['BB_Middle'] + (bb_std * 2)
    ohlc_data['BB_Lower'] = ohlc_data['BB_Middle'] - (bb_std * 2)

if show_atr:
    high_low = ohlc_data['high'] - ohlc_data['low']
    high_close = abs(ohlc_data['high'] - ohlc_data['close'].shift())
    low_close = abs(ohlc_data['low'] - ohlc_data['close'].shift())
    true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    ohlc_data['ATR'] = true_range.rolling(window=14).mean()

if show_stoch:
    low_14 = ohlc_data['low'].rolling(window=14).min()
    high_14 = ohlc_data['high'].rolling(window=14).max()
    ohlc_data['Stoch_K'] = 100 * ((ohlc_data['close'] - low_14) / (high_14 - low_14))
    ohlc_data['Stoch_D'] = ohlc_data['Stoch_K'].rolling(window=3).mean()

if show_adx:
    plus_dm = ohlc_data['high'].diff()
    minus_dm = -ohlc_data['low'].diff()
    plus_dm[plus_dm < 0] = 0
    minus_dm[minus_dm < 0] = 0
    
    high_low = ohlc_data['high'] - ohlc_data['low']
    high_close = abs(ohlc_data['high'] - ohlc_data['close'].shift())
    low_close = abs(ohlc_data['low'] - ohlc_data['close'].shift())
    true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    atr = true_range.rolling(window=14).mean()
    
    plus_di = 100 * (plus_dm.rolling(window=14).mean() / atr)
    minus_di = 100 * (minus_dm.rolling(window=14).mean() / atr)
    dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
    ohlc_data['ADX'] = dx.rolling(window=14).mean()
    ohlc_data['Plus_DI'] = plus_di
    ohlc_data['Minus_DI'] = minus_di

if show_obv:
    obv = [0]
    for i in range(1, len(ohlc_data)):
        if ohlc_data['close'].iloc[i] > ohlc_data['close'].iloc[i-1]:
            obv.append(obv[-1] + ohlc_data['volume'].iloc[i])
        elif ohlc_data['close'].iloc[i] < ohlc_data['close'].iloc[i-1]:
            obv.append(obv[-1] - ohlc_data['volume'].iloc[i])
        else:
            obv.append(obv[-1])
    ohlc_data['OBV'] = obv

fig = go.Figure(data=[go.Candlestick(
    x=ohlc_data.index,
    open=ohlc_data['open'],
    high=ohlc_data['high'],
    low=ohlc_data['low'],
    close=ohlc_data['close'],
    increasing=dict(line=dict(color='#089981', width=1), fillcolor='#089981'),
    decreasing=dict(line=dict(color='#f23645', width=1), fillcolor='#f23645'),
    name=selected_symbol
)])

if show_ma:
    fig.add_trace(go.Scatter(
        x=ohlc_data.index, y=ohlc_data['MA_20'],
        name='MA 20', line=dict(color='orange', width=2)
    ))
    fig.add_trace(go.Scatter(
        x=ohlc_data.index, y=ohlc_data['MA_50'],
        name='MA 50', line=dict(color='blue', width=2)
    ))

if show_bb:
    fig.add_trace(go.Scatter(
        x=ohlc_data.index, y=ohlc_data['BB_Upper'],
        name='BB Upper', line=dict(color='gray', width=1, dash='dash')
    ))
    fig.add_trace(go.Scatter(
        x=ohlc_data.index, y=ohlc_data['BB_Middle'],
        name='BB Middle', line=dict(color='gray', width=1)
    ))
    fig.add_trace(go.Scatter(
        x=ohlc_data.index, y=ohlc_data['BB_Lower'],
        name='BB Lower', line=dict(color='gray', width=1, dash='dash'),
        fill='tonexty', fillcolor='rgba(128, 128, 128, 0.1)'
    ))

if show_vwap:
    fig.add_trace(go.Scatter(
        x=ohlc_data.index, y=ohlc_data['VWAP'],
        name='VWAP', line=dict(color='#FFA500', width=3, dash='dot'),
        mode='lines'
    ))

fig.update_layout(
    title=dict(text=f"{selected_symbol} Candlestick Chart", font=dict(color='#333', size=14), x=0),
    paper_bgcolor='#f0f2f5',
    plot_bgcolor='#ffffff',
    font=dict(color='#333333'),
    height=450,
    margin=dict(l=50, r=50, t=50, b=50),
    xaxis=dict(
        showgrid=True, gridcolor='#e0e0e0', linecolor='#ccc',
        tickfont=dict(color='#666'), rangeslider=dict(visible=False)
    ),
    yaxis=dict(
        showgrid=True, gridcolor='#e0e0e0', linecolor='#ccc',
        tickfont=dict(color='#666'), tickprefix='$', side='right'
    ),
    showlegend=(show_ma or show_bb or show_vwap),
    hovermode='x unified',
    dragmode='zoom'
)

# Enable zoom and pan controls
fig.update_xaxes(fixedrange=False)
fig.update_yaxes(fixedrange=False)

config = {
    'scrollZoom': True,
    'displayModeBar': True,
    'modeBarButtonsToAdd': ['select2d', 'lasso2d'],
    'modeBarButtonsToRemove': [],
    'displaylogo': False
}

st.plotly_chart(fig, use_container_width=True, config=config)

if show_vwap:
    st.caption("**VWAP (Volume Weighted Average Price)**: Pris över VWAP = Bullish trend, Pris under VWAP = Bearish trend. Institutionella traders använder VWAP som benchmark.")


# Volume Chart
st.subheader("Volume Chart")
fig_vol = go.Figure()
colors = ['#089981' if ohlc_data['close'].iloc[i] >= ohlc_data['open'].iloc[i] 
          else '#f23645' for i in range(len(ohlc_data))]
fig_vol.add_trace(go.Bar(
    x=ohlc_data.index, 
    y=ohlc_data['volume'],
    marker_color=colors,
    name='Volume'
))
fig_vol.update_layout(
    paper_bgcolor='#f0f2f5', 
    plot_bgcolor='#ffffff',
    font=dict(color='#333333'), 
    height=200,
    yaxis=dict(tickfont=dict(color='#666'), title='Volume'),
    xaxis=dict(showgrid=True, gridcolor='#e0e0e0', tickfont=dict(color='#666')),
    margin=dict(l=50, r=50, t=30, b=30),
    showlegend=False
)
st.plotly_chart(fig_vol, use_container_width=True)

if show_rsi:
    st.subheader("RSI (Relative Strength Index)")
    fig_rsi = go.Figure()
    fig_rsi.add_trace(go.Scatter(
        x=ohlc_data.index, y=ohlc_data['RSI'],
        name='RSI', line=dict(color='purple', width=2)
    ))
    fig_rsi.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="Overbought (70)")
    fig_rsi.add_hline(y=30, line_dash="dash", line_color="green", annotation_text="Oversold (30)")
    fig_rsi.update_layout(
        paper_bgcolor='#f0f2f5', plot_bgcolor='#ffffff',
        font=dict(color='#333333'), height=250,
        yaxis=dict(range=[0, 100], tickfont=dict(color='#666')),
        xaxis=dict(showgrid=True, gridcolor='#e0e0e0', tickfont=dict(color='#666')),
        margin=dict(l=50, r=50, t=30, b=30)
    )
    st.plotly_chart(fig_rsi, use_container_width=True)

if show_macd:
    st.subheader("MACD (Moving Average Convergence Divergence)")
    fig_macd = go.Figure()
    fig_macd.add_trace(go.Scatter(
        x=ohlc_data.index, y=ohlc_data['MACD'],
        name='MACD', line=dict(color='blue', width=2)
    ))
    fig_macd.add_trace(go.Scatter(
        x=ohlc_data.index, y=ohlc_data['Signal'],
        name='Signal', line=dict(color='red', width=2)
    ))
    fig_macd.add_hline(y=0, line_dash="dash", line_color="gray")
    fig_macd.update_layout(
        paper_bgcolor='#f0f2f5', plot_bgcolor='#ffffff',
        font=dict(color='#333333'), height=250,
        yaxis=dict(tickfont=dict(color='#666')),
        xaxis=dict(showgrid=True, gridcolor='#e0e0e0', tickfont=dict(color='#666')),
        margin=dict(l=50, r=50, t=30, b=30),
        showlegend=True
    )
    st.plotly_chart(fig_macd, use_container_width=True)

# ATR - Average True Range (Volatility)
if show_atr:
    st.markdown("---")
    st.subheader("ATR (Average True Range) - Volatilitetsmätare")
    fig_atr = go.Figure()
    fig_atr.add_trace(go.Scatter(
        x=ohlc_data.index, y=ohlc_data['ATR'],
        name='ATR', line=dict(color='#ff6b6b', width=2),
        fill='tozeroy', fillcolor='rgba(255, 107, 107, 0.1)'
    ))
    fig_atr.update_layout(
        paper_bgcolor='#f0f2f5', plot_bgcolor='#ffffff',
        font=dict(color='#333333'), height=250,
        yaxis=dict(tickfont=dict(color='#666'), title='ATR Value'),
        xaxis=dict(showgrid=True, gridcolor='#e0e0e0', tickfont=dict(color='#666')),
        margin=dict(l=50, r=50, t=30, b=30)
    )
    st.plotly_chart(fig_atr, use_container_width=True)
    st.caption("Högre ATR = Högre volatilitet. Användbart för att sätta stop-loss nivåer.")

# Stochastic Oscillator
if show_stoch:
    st.markdown("---")
    st.subheader("Stochastic Oscillator - Momentum Indikator")
    fig_stoch = go.Figure()
    fig_stoch.add_trace(go.Scatter(
        x=ohlc_data.index, y=ohlc_data['Stoch_K'],
        name='%K', line=dict(color='#4ecdc4', width=2)
    ))
    fig_stoch.add_trace(go.Scatter(
        x=ohlc_data.index, y=ohlc_data['Stoch_D'],
        name='%D', line=dict(color='#ff6b6b', width=2)
    ))
    fig_stoch.add_hline(y=80, line_dash="dash", line_color="red", annotation_text="Overbought (80)")
    fig_stoch.add_hline(y=20, line_dash="dash", line_color="green", annotation_text="Oversold (20)")
    fig_stoch.update_layout(
        paper_bgcolor='#f0f2f5', plot_bgcolor='#ffffff',
        font=dict(color='#333333'), height=250,
        yaxis=dict(range=[0, 100], tickfont=dict(color='#666')),
        xaxis=dict(showgrid=True, gridcolor='#e0e0e0', tickfont=dict(color='#666')),
        margin=dict(l=50, r=50, t=30, b=30),
        showlegend=True
    )
    st.plotly_chart(fig_stoch, use_container_width=True)
    st.caption(">80 = Överköpt, <20 = Översålt. Korsningar mellan %K och %D ger signaler.")

# ADX - Average Directional Index
if show_adx:
    st.markdown("---")
    st.subheader("ADX (Average Directional Index) - Trend Styrka")
    fig_adx = go.Figure()
    fig_adx.add_trace(go.Scatter(
        x=ohlc_data.index, y=ohlc_data['ADX'],
        name='ADX', line=dict(color='#95a5a6', width=3)
    ))
    fig_adx.add_trace(go.Scatter(
        x=ohlc_data.index, y=ohlc_data['Plus_DI'],
        name='+DI', line=dict(color='#2ecc71', width=2)
    ))
    fig_adx.add_trace(go.Scatter(
        x=ohlc_data.index, y=ohlc_data['Minus_DI'],
        name='-DI', line=dict(color='#e74c3c', width=2)
    ))
    fig_adx.add_hline(y=25, line_dash="dash", line_color="gray", annotation_text="Stark Trend (25)")
    fig_adx.update_layout(
        paper_bgcolor='#f0f2f5', plot_bgcolor='#ffffff',
        font=dict(color='#333333'), height=250,
        yaxis=dict(tickfont=dict(color='#666')),
        xaxis=dict(showgrid=True, gridcolor='#e0e0e0', tickfont=dict(color='#666')),
        margin=dict(l=50, r=50, t=30, b=30),
        showlegend=True
    )
    st.plotly_chart(fig_adx, use_container_width=True)
    st.caption("ADX >25 = Stark trend. +DI > -DI = Upptrend, +DI < -DI = Nedtrend.")

# OBV - On-Balance Volume
if show_obv:
    st.markdown("---")
    st.subheader("OBV (On-Balance Volume) - Volym Momentum")
    fig_obv = go.Figure()
    fig_obv.add_trace(go.Scatter(
        x=ohlc_data.index, y=ohlc_data['OBV'],
        name='OBV', line=dict(color='#9b59b6', width=2),
        fill='tozeroy', fillcolor='rgba(155, 89, 182, 0.1)'
    ))
    fig_obv.update_layout(
        paper_bgcolor='#f0f2f5', plot_bgcolor='#ffffff',
        font=dict(color='#333333'), height=250,
        yaxis=dict(tickfont=dict(color='#666'), title='OBV'),
        xaxis=dict(showgrid=True, gridcolor='#e0e0e0', tickfont=dict(color='#666')),
        margin=dict(l=50, r=50, t=30, b=30)
    )
    st.plotly_chart(fig_obv, use_container_width=True)
    st.caption("Stigande OBV = Köptryck ökar, Fallande OBV = Säljtryck ökar. Bekräftar pristrender.")

st.markdown("---")
st.caption(f"TradingFlow Dashboard • Data: PostgreSQL (CoinMarketCap API) • Last update: {time.strftime('%H:%M:%S')}")
