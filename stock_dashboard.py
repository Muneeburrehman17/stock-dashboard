import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import numpy as np

# Page configuration
st.set_page_config(
    page_title="Stock Market Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
    }
    .sidebar .sidebar-content {
        background-color: #f8f9fa;
    }
</style>
""", unsafe_allow_html=True)

# Main title
st.markdown('<h1 class="main-header">📈 Stock Market Dashboard</h1>', unsafe_allow_html=True)

# Sidebar
st.sidebar.header("🔧 Dashboard Controls")

# Stock selection
popular_stocks = {
    'Apple': 'AAPL',
    'Microsoft': 'MSFT',
    'Google': 'GOOGL',
    'Amazon': 'AMZN',
    'Tesla': 'TSLA',
    'Meta': 'META',
    'Netflix': 'NFLX',
    'NVIDIA': 'NVDA'
}

selected_stock = st.sidebar.selectbox(
    "Select Stock",
    options=list(popular_stocks.keys()),
    index=0
)

# Time period selection
time_periods = {
    '1 Week': '7d',
    '1 Month': '1mo',
    '3 Months': '3mo',
    '6 Months': '6mo',
    '1 Year': '1y',
    '2 Years': '2y'
}

selected_period = st.sidebar.selectbox(
    "Select Time Period",
    options=list(time_periods.keys()),
    index=2
)

# Get stock symbol
stock_symbol = popular_stocks[selected_stock]

# Fetch stock data
@st.cache_data(ttl=300)  # Cache for 5 minutes
def get_stock_data(symbol, period):
    try:
        stock = yf.Ticker(symbol)
        data = stock.history(period=period)
        info = stock.info
        return data, info
    except Exception as e:
        st.error(f"Error fetching data: {e}")
        return None, None

# Load data
with st.spinner(f'Loading {selected_stock} data...'):
    stock_data, stock_info = get_stock_data(stock_symbol, time_periods[selected_period])

if stock_data is not None and not stock_data.empty:
    # Current price and metrics
    current_price = stock_data['Close'].iloc[-1]
    previous_price = stock_data['Close'].iloc[-2]
    price_change = current_price - previous_price
    price_change_pct = (price_change / previous_price) * 100

    # Display key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Current Price",
            value=f"${current_price:.2f}",
            delta=f"{price_change:.2f} ({price_change_pct:.2f}%)"
        )
    
    with col2:
        st.metric(
            label="Volume",
            value=f"{stock_data['Volume'].iloc[-1]:,}"
        )
    
    with col3:
        high_52w = stock_data['High'].max()
        st.metric(
            label="52W High",
            value=f"${high_52w:.2f}"
        )
    
    with col4:
        low_52w = stock_data['Low'].min()
        st.metric(
            label="52W Low",
            value=f"${low_52w:.2f}"
        )

    # Main chart
    st.subheader(f"📊 {selected_stock} Stock Price Chart")
    
    fig = go.Figure()
    
    # Candlestick chart
    fig.add_trace(go.Candlestick(
        x=stock_data.index,
        open=stock_data['Open'],
        high=stock_data['High'],
        low=stock_data['Low'],
        close=stock_data['Close'],
        name=selected_stock
    ))
    
    fig.update_layout(
        title=f"{selected_stock} ({stock_symbol}) - {selected_period}",
        yaxis_title="Price ($)",
        xaxis_title="Date",
        height=500,
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)

    # Technical indicators
    st.subheader("📈 Technical Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Moving averages
        stock_data['MA20'] = stock_data['Close'].rolling(window=20).mean()
        stock_data['MA50'] = stock_data['Close'].rolling(window=50).mean()
        
        fig_ma = go.Figure()
        fig_ma.add_trace(go.Scatter(x=stock_data.index, y=stock_data['Close'], name='Close Price'))
        fig_ma.add_trace(go.Scatter(x=stock_data.index, y=stock_data['MA20'], name='MA20'))
        fig_ma.add_trace(go.Scatter(x=stock_data.index, y=stock_data['MA50'], name='MA50'))
        
        fig_ma.update_layout(title="Moving Averages", height=400)
        st.plotly_chart(fig_ma, use_container_width=True)
    
    with col2:
        # Volume chart
        fig_vol = px.bar(x=stock_data.index, y=stock_data['Volume'], title="Trading Volume")
        fig_vol.update_layout(height=400)
        st.plotly_chart(fig_vol, use_container_width=True)

    # Stock information
    if stock_info:
        st.subheader("ℹ️ Company Information")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write(f"**Company:** {stock_info.get('longName', 'N/A')}")
            st.write(f"**Sector:** {stock_info.get('sector', 'N/A')}")
            st.write(f"**Industry:** {stock_info.get('industry', 'N/A')}")
            st.write(f"**Market Cap:** ${stock_info.get('marketCap', 0):,}")
        
        with col2:
            st.write(f"**P/E Ratio:** {stock_info.get('trailingPE', 'N/A')}")
            st.write(f"**Dividend Yield:** {stock_info.get('dividendYield', 'N/A')}")
            st.write(f"**Beta:** {stock_info.get('beta', 'N/A')}")
            st.write(f"**52W Change:** {stock_info.get('52WeekChange', 'N/A')}")

    # Recent news (if available)
    st.subheader("📰 Recent News")
    try:
        stock = yf.Ticker(stock_symbol)
        news = stock.news[:5]  # Get latest 5 news items
        
        for item in news:
            with st.expander(f"📄 {item['title']}"):
                st.write(f"**Publisher:** {item.get('publisher', 'Unknown')}")
                st.write(f"**Published:** {datetime.fromtimestamp(item['providerPublishTime']).strftime('%Y-%m-%d %H:%M')}")
                st.write(item.get('summary', 'No summary available'))
                if item.get('link'):
                    st.markdown(f"[Read more]({item['link']})")
    except:
        st.write("News data not available")

    # Data table
    with st.expander("📋 View Raw Data"):
        st.dataframe(stock_data.tail(20))

else:
    st.error("Unable to fetch stock data. Please try again later.")

# Footer
st.markdown("---")
st.markdown("**Disclaimer:** This dashboard is for educational purposes only. Not financial advice.")