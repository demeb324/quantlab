
from pathlib import Path

import pandas as pd

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "data" / "raw" / "spy_historical.csv"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "spy_backtest.csv"

# Assumed cost per transaction (0.1%)
TRANSACTION_COST = 0.001

def load_data() -> pd.DataFrame:
    """Load historical market data."""

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Market data not found: {DATA_PATH}"
        )

    data = pd.read_csv(
        DATA_PATH,
        index_col=0,
        parse_dates=True
    )

    required_columns = ["Close", "SMA_20", "SMA_50"]

    if not all(column in data.columns for column in required_columns):
        raise ValueError("Historical data is missing required columns.")

    data = data.dropna(subset=required_columns).copy()

    return data

def run_backtest(data: pd.DataFrame) -> pd.DataFrame:
    """Backtest a moving-average crossover strategy."""

    data = data.copy()

    # Strategy signal:
    # 1 = bullish trend
    # 0 = bearish or neutral trend
    data["Signal"] = (
        data["SMA_20"] > data["SMA_50"]
    ).astype(int)

    # Use the previous session's signal.
    data["Position"] = data["Signal"].shift(1).fillna(0)

    # Daily market returns
    data["Market_Return"] = (
        data["Close"].pct_change().fillna(0)
    )

    # Detect entries and exits
    data["Turnover"] = (
        data["Position"].diff().abs().fillna(0)
    )

    # Apply transaction costs
    data["Transaction_Cost"] = (
        data["Turnover"] * TRANSACTION_COST
    )

    # Strategy returns after transaction costs
    data["Strategy_Return"] = (
        data["Position"] * data["Market_Return"]
        - data["Transaction_Cost"]
    )

    # Portfolio values, starting at $10,000
    data["Strategy_Equity"] = (
        10000 * (1 + data["Strategy_Return"]).cumprod()
    )

    data["Buy_Hold_Equity"] = (
        10000 * (1 + data["Market_Return"]).cumprod()
    )

    return data

def calculate_metrics(data: pd.DataFrame, equity_column: str):
    """Calculate portfolio performance metrics."""

    equity = data[equity_column]

    total_return = equity.iloc[-1] / equity.iloc[0] - 1

    annualized_return = (
        (equity.iloc[-1] / equity.iloc[0])
        ** (252 / len(data))
    ) - 1

    drawdown = equity / equity.cummax() - 1
    max_drawdown = drawdown.min()

    return {
        "Total Return": total_return,
        "Annualized Return": annualized_return,
        "Maximum Drawdown": max_drawdown,
        "Final Portfolio": equity.iloc[-1]
    }

def main():

    data = load_data()
    results = run_backtest(data)

    strategy_metrics = calculate_metrics(
        results, "Strategy_Equity"
    )

    benchmark_metrics = calculate_metrics(
        results, "Buy_Hold_Equity"
    )

    entries = int(
        (results["Position"].diff() == 1).sum()
    )

    exits = int(
        (results["Position"].diff() == -1).sum()
    )

    print("\n=== SPY BACKTEST RESULTS ===")

    print("\nMoving Average Strategy")

    for metric, value in strategy_metrics.items():
        if metric == "Final Portfolio":
            print(f"{metric}: ${value:,.2f}")
        else:
            print(f"{metric}: {value:.2%}")

    print("\nBuy and Hold Benchmark")

    for metric, value in benchmark_metrics.items():
        if metric == "Final Portfolio":
            print(f"{metric}: ${value:,.2f}")
        else:
            print(f"{metric}: {value:.2%}")

    print("\nTrading Activity")
    print(f"Entries: {entries}")
    print(f"Exits: {exits}")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(OUTPUT_PATH)

    print(f"\nResults saved to: {OUTPUT_PATH}")

if __name__ == "__main__":
    main()