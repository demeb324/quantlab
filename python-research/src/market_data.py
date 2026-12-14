
import yfinance as yf
import pandas as pd


def download_market_data(
    ticker: str,
    period: str = "1y",
    interval: str = "1d"
) -> pd.DataFrame:

    print(f"Downloading historical data for {ticker}...")

    stock = yf.Ticker(ticker)

    data = stock.history(
        period=period,
        interval=interval,
        auto_adjust=True
    )

    if data.empty:
        raise ValueError(f"No market data found for {ticker}")

    return data


def calculate_indicators(data: pd.DataFrame) -> pd.DataFrame:

    data = data.copy()

    # Daily percentage returns
    data["Daily_Return"] = data["Close"].pct_change()

    # Moving averages
    data["SMA_20"] = data["Close"].rolling(20).mean()
    data["SMA_50"] = data["Close"].rolling(50).mean()

    # Relative Strength Index (RSI)
    delta = data["Close"].diff()

    gains = delta.clip(lower=0)
    losses = -delta.clip(upper=0)

    avg_gain = gains.ewm(
        alpha=1 / 14,
        min_periods=14,
        adjust=False
    ).mean()

    avg_loss = losses.ewm(
        alpha=1 / 14,
        min_periods=14,
        adjust=False
    ).mean()

    relative_strength = avg_gain / avg_loss

    data["RSI_14"] = 100 - (
        100 / (1 + relative_strength)
    )

    return data


def main():

    ticker = "SPY"

    data = download_market_data(ticker)

    data = calculate_indicators(data)

    latest = data.iloc[-1]

    print("\n=== MARKET REPORT ===")
    print(f"Ticker: {ticker}")
    print(f"Latest close: ${latest['Close']:.2f}")
    print(f"20-day SMA: ${latest['SMA_20']:.2f}")
    print(f"50-day SMA: ${latest['SMA_50']:.2f}")
    print(f"RSI (14): {latest['RSI_14']:.2f}")

    print("\nLatest 5 trading sessions:")
    print(data[["Close", "SMA_20", "SMA_50", "RSI_14"]].tail())

    data.to_csv("../data/raw/spy_historical.csv")

    print("\nHistorical data saved successfully.")


if __name__ == "__main__":
    main()
