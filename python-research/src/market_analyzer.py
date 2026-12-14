
import numpy as np
import pandas as pd


def analyze_prices(prices: list[float]) -> None:
    """Calculate basic performance statistics from closing prices."""

    data = pd.Series(prices, dtype=float)

    daily_returns = data.pct_change().dropna()

    total_return = (data.iloc[-1] / data.iloc[0]) - 1
    average_return = daily_returns.mean()
    volatility = daily_returns.std()

    print("=== Market Analysis ===")
    print(f"Starting price: ${data.iloc[0]:.2f}")
    print(f"Ending price:   ${data.iloc[-1]:.2f}")
    print(f"Total return:   {total_return:.2%}")
    print(f"Average daily return: {average_return:.4%}")
    print(f"Daily volatility:     {volatility:.4%}")


if __name__ == "__main__":
    # Sample closing prices for testing
    sample_prices = [
        100.00, 101.50, 102.00, 100.75,
        103.00, 104.50, 103.75, 106.00
    ]

    analyze_prices(sample_prices)
