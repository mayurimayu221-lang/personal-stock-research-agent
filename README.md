# Personal Stock Research Agent

A beginner-friendly research dashboard for NSE/BSE-listed equities.

## Current version
- Downloads historical candles through yfinance.
- Calculates EMA 20/50/200, RSI 14, MACD and relative volume.
- Displays a chart, observations and recent data.

## Not included yet
News verification, company fundamentals, FII/DII flows, bulk/block deal monitoring,
AI-generated research reports, portfolio tracking and automated alerts.

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Create and activate a virtual environment.
4. Install dependencies: `pip install -r requirements.txt`
5. Start the app: `streamlit run app.py`

## Example NSE symbols
- `RELIANCE.NS`
- `TCS.NS`
- `INFY.NS`
- `HDFCBANK.NS`

Yahoo Finance is an unofficial data source for this prototype. Data can be delayed,
incomplete or revised. Do not use this prototype as the sole basis for investment decisions.
