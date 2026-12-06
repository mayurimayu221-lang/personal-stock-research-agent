import streamlit as st
import yfinance as yf
from technical_analysis import add_indicators, technical_summary

st.set_page_config(page_title="Personal Stock Research Agent", page_icon="📈", layout="wide")
st.title("📈 Personal Stock Research Agent")
st.caption("Indian equities · Research support only · Not a buy/sell recommendation")

with st.sidebar:
    st.header("Research settings")
    ticker = st.text_input("NSE ticker", value="RELIANCE.NS",
                           help="Examples: TCS.NS, INFY.NS, HDFCBANK.NS")
    period = st.selectbox("Historical period", ["3mo", "6mo", "1y", "2y", "5y"], index=2)
    interval = st.selectbox("Candle interval", ["1d", "1wk"], index=0)
    mode = st.radio("Research mode", ["Swing trading", "Long-term investing"])

if st.button("Analyse stock", type="primary"):
    try:
        with st.spinner("Downloading historical data..."):
            raw = yf.download(ticker.strip().upper(), period=period, interval=interval,
                              auto_adjust=True, progress=False)
        if raw.empty:
            st.error("No price data returned. Check the ticker symbol and try again.")
            st.stop()

        data = add_indicators(raw)
        summary = technical_summary(data)
        latest = data.iloc[-1]

        st.subheader(f"{ticker.upper()} · {mode}")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Latest close", f"₹{float(latest['Close']):,.2f}")
        c2.metric("RSI (14)", f"{latest['RSI_14']:.1f}" if latest['RSI_14'] == latest['RSI_14'] else "N/A")
        c3.metric("EMA 20", f"₹{latest['EMA_20']:,.2f}" if latest['EMA_20'] == latest['EMA_20'] else "N/A")
        c4.metric("EMA 50", f"₹{latest['EMA_50']:,.2f}" if latest['EMA_50'] == latest['EMA_50'] else "N/A")

        st.subheader("Price and moving averages")
        chart_cols = ["Close", "EMA_20", "EMA_50", "EMA_200"]
        st.line_chart(data[chart_cols].dropna(how="all"))

        st.subheader("Technical observations")
        for item in summary:
            st.write(f"- {item}")

        st.subheader("Recent market data")
        st.dataframe(data.tail(15), use_container_width=True)

        st.info(
            "This first version analyses historical price data only. It does not yet verify "
            "news, company filings, FII/DII activity, bulk/block deals or fundamentals. "
            "Yahoo Finance data may be delayed, incomplete or revised."
        )
        st.caption(f"Last available candle in downloaded data: {data.index[-1]}")
    except Exception as exc:
        st.error(f"Could not complete the analysis: {exc}")
else:
    st.markdown("""
    ### Start here
    1. Enter an NSE ticker such as `RELIANCE.NS` or `TCS.NS`.
    2. Choose a historical period.
    3. Select swing or long-term research mode.
    4. Click **Analyse stock**.

    The first milestone is to verify reliable data retrieval and indicator calculations.
    """)
