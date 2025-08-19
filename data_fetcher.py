import pandas as pd

from bitget_api import BitgetAPI
from config import (
    API_KEY,
    API_SECRET,
    API_PASSPHRASE,
    SYMBOL,
    CANDLE_GRANULARITY,
)


def fetch_historical(api: BitgetAPI, *, limit: int = 1000) -> pd.DataFrame:
    """Return a DataFrame with historical candles."""
    candles = api.get_candles(SYMBOL, CANDLE_GRANULARITY, limit)
    df = pd.DataFrame(candles, columns=[
        "timestamp",
        "open",
        "high",
        "low",
        "close",
        "volume",
    ])
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
    df = df.sort_values("timestamp")
    return df


if __name__ == "__main__":
    api = BitgetAPI(API_KEY, API_SECRET, API_PASSPHRASE)
    df = fetch_historical(api)
    csv_path = f"{SYMBOL}_{CANDLE_GRANULARITY}.csv"
    df.to_csv(csv_path, index=False)
    print(f"Saved {len(df)} rows to {csv_path}")