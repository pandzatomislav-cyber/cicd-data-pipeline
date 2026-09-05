import pandas as pd


class DataQualityError(ValueError):
    """Raised when input data fails a pipeline quality gate."""


def transform(df: pd.DataFrame) -> pd.DataFrame:
    """Enrich market data with technical indicators and quality checks."""
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)

    # ── Data quality checks ───────────────────────────────────────────────────
    # These are raised, not asserted: `python -O` strips assert statements
    # entirely, which would silently disable the whole gate in production.
    if df["close"].isna().any():
        raise DataQualityError("Null values found in close price")
    if not (df["high"] >= df["low"]).all():
        raise DataQualityError("High must be >= low")
    if not (df["volume"] > 0).all():
        raise DataQualityError("Volume must be positive")

    # ── Technical indicators ──────────────────────────────────────────────────
    df["daily_return"]   = df["close"].pct_change().round(6)
    df["ma_7"]           = df["close"].rolling(7).mean().round(4)
    df["ma_30"]          = df["close"].rolling(30).mean().round(4)
    df["ma_90"]          = df["close"].rolling(90).mean().round(4)
    df["volatility_30"]  = df["daily_return"].rolling(30).std().round(6)
    df["price_range"]    = (df["high"] - df["low"]).round(4)
    df["vwap"]           = ((df["close"] + df["high"] + df["low"]) / 3).round(4)

    # ── Trend signal ──────────────────────────────────────────────────────────
    df["trend"] = "Neutral"
    df.loc[df["ma_7"] > df["ma_30"], "trend"] = "Bullish"
    df.loc[df["ma_7"] < df["ma_30"], "trend"] = "Bearish"

    # ── Drop warm-up rows (insufficient rolling window data) ─────────────────
    df = df.dropna(subset=["ma_30"]).reset_index(drop=True)

    print(f"[TRANSFORM] {len(df)} rows after enrichment | "
          f"Avg close: {df['close'].mean():.2f} | "
          f"Volatility: {df['volatility_30'].mean():.4f}")
    return df
