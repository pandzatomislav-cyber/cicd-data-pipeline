import pandas as pd
import sqlite3
import os


DB_PATH  = "output/market_data.db"
CSV_PATH = "output/market_data.csv"


def load(df: pd.DataFrame) -> None:
    """Load enriched data to SQLite and CSV."""
    os.makedirs("output", exist_ok=True)

    # ── SQLite ────────────────────────────────────────────────────────────────
    conn = sqlite3.connect(DB_PATH)
    df.to_sql("market_data", conn, if_exists="replace", index=False)

    conn.execute("""
        CREATE VIEW IF NOT EXISTS bullish_days AS
        SELECT date, ticker, close, ma_7, ma_30, daily_return
        FROM market_data WHERE trend = 'Bullish'
        ORDER BY date
    """)
    conn.commit()
    conn.close()

    # ── CSV ───────────────────────────────────────────────────────────────────
    df.to_csv(CSV_PATH, index=False)

    print(f"[LOAD] {len(df)} rows -> {DB_PATH}")
    print(f"[LOAD] {len(df)} rows -> {CSV_PATH}")


def validate_output() -> bool:
    """Validate the output database has data."""
    if not os.path.exists(DB_PATH):
        return False
    conn  = sqlite3.connect(DB_PATH)
    count = conn.execute("SELECT COUNT(*) FROM market_data").fetchone()[0]
    conn.close()
    return count > 0
