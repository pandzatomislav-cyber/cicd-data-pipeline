import pandas as pd
import numpy as np
from datetime import datetime, timedelta


def generate_market_data(ticker: str = "ACME", days: int = 365, seed: int = 42) -> pd.DataFrame:
    """Generate simulated daily stock market data."""
    np.random.seed(seed)

    dates  = [datetime(2024, 1, 1) + timedelta(days=i) for i in range(days)]
    dates  = [d for d in dates if d.weekday() < 5]  # weekdays only

    price  = 100.0
    prices = []
    for _ in dates:
        change = np.random.normal(0.0005, 0.015)
        price  = max(price * (1 + change), 1.0)
        prices.append(round(price, 4))

    volumes = np.random.randint(500_000, 5_000_000, len(dates)).tolist()

    df = pd.DataFrame({
        "date":   [d.strftime("%Y-%m-%d") for d in dates],
        "ticker": ticker,
        "open":   [round(p * np.random.uniform(0.99, 1.01), 4) for p in prices],
        "high":   [round(p * np.random.uniform(1.00, 1.03), 4) for p in prices],
        "low":    [round(p * np.random.uniform(0.97, 1.00), 4) for p in prices],
        "close":  prices,
        "volume": volumes,
    })

    return df


def extract(ticker: str = "ACME") -> pd.DataFrame:
    df = generate_market_data(ticker)
    print(f"[EXTRACT] {len(df)} trading days for {ticker}")
    return df
