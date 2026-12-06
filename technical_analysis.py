import pandas as pd
from ta.momentum import RSIIndicator
from ta.trend import MACD, EMAIndicator

def _flatten_yfinance_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Convert yfinance's occasional MultiIndex columns into simple OHLCV names."""
    out = df.copy()
    if isinstance(out.columns, pd.MultiIndex):
        out.columns = out.columns.get_level_values(0)
    out.columns = [str(c).title() for c in out.columns]
    return out

def add_indicators(price_data: pd.DataFrame) -> pd.DataFrame:
    df = _flatten_yfinance_columns(price_data)
    required = {"Close", "High", "Low", "Volume"}
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Price data is missing required columns: {sorted(missing)}")

    close = pd.to_numeric(df["Close"], errors="coerce")
    df["EMA_20"] = EMAIndicator(close=close, window=20).ema_indicator()
    df["EMA_50"] = EMAIndicator(close=close, window=50).ema_indicator()
    df["EMA_200"] = EMAIndicator(close=close, window=200).ema_indicator()
    df["RSI_14"] = RSIIndicator(close=close, window=14).rsi()

    macd = MACD(close=close, window_slow=26, window_fast=12, window_sign=9)
    df["MACD"] = macd.macd()
    df["MACD_SIGNAL"] = macd.macd_signal()
    df["MACD_HIST"] = macd.macd_diff()

    df["VOLUME_AVG_20"] = pd.to_numeric(df["Volume"], errors="coerce").rolling(20).mean()
    df["VOLUME_RATIO_20"] = df["Volume"] / df["VOLUME_AVG_20"]
    return df

def technical_summary(df: pd.DataFrame) -> list[str]:
    latest = df.iloc[-1]
    messages = []

    if pd.notna(latest["EMA_20"]) and pd.notna(latest["EMA_50"]):
        if latest["Close"] > latest["EMA_20"] > latest["EMA_50"]:
            messages.append("Close is above EMA 20, and EMA 20 is above EMA 50: a positive short/medium-term trend configuration.")
        elif latest["Close"] < latest["EMA_20"] < latest["EMA_50"]:
            messages.append("Close is below EMA 20, and EMA 20 is below EMA 50: a weak short/medium-term trend configuration.")
        else:
            messages.append("Price and EMA 20/50 are mixed; trend confirmation is not clear.")

    rsi = latest["RSI_14"]
    if pd.notna(rsi):
        if rsi >= 70:
            messages.append(f"RSI is {rsi:.1f}: momentum is strong but the stock may be overbought.")
        elif rsi <= 30:
            messages.append(f"RSI is {rsi:.1f}: momentum is weak and the stock may be oversold.")
        else:
            messages.append(f"RSI is {rsi:.1f}: it is between the conventional 30 and 70 reference levels.")

    if pd.notna(latest["MACD"]) and pd.notna(latest["MACD_SIGNAL"]):
        state = "above" if latest["MACD"] > latest["MACD_SIGNAL"] else "below"
        messages.append(f"MACD is {state} its signal line on the latest candle.")

    ratio = latest["VOLUME_RATIO_20"]
    if pd.notna(ratio):
        messages.append(f"Latest volume is {ratio:.2f} times its 20-candle average.")

    if not messages:
        messages.append("Not enough historical candles to calculate all indicators. Try a longer period.")
    return messages
