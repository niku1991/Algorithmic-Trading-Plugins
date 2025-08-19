from __future__ import annotations

from datetime import datetime

import numpy as np

from bitget_api import BitgetAPI
from config import (
    API_KEY,
    API_SECRET,
    API_PASSPHRASE,
    SYMBOL,
    CANDLE_GRANULARITY,
)
from model import predict_next


class TradingBot:
    """Basic example of an AI-driven trading bot for Bitget futures."""

    def __init__(self, api: BitgetAPI, *, model_path: str = "model.h5", scaler_path: str = "scaler.save"):
        self.api = api
        self.model_path = model_path
        self.scaler_path = scaler_path

    # ------------------------------------------------------------------
    # Core loop
    # ------------------------------------------------------------------
    def run_once(self):
        candles = self.api.get_candles(SYMBOL, CANDLE_GRANULARITY, 120)
        closes = np.array([float(c["close"]) for c in candles])
        latest_price = closes[-1]
        predicted = predict_next(self.model_path, self.scaler_path, closes)

        ts = datetime.utcnow().isoformat()
        print(f"[{ts}] {SYMBOL}: last={latest_price:.2f} predicted_next={predicted:.2f}")

        threshold = 0.002  # 0.2% move
        if predicted > latest_price * (1 + threshold):
            print("Signal: LONG (buy)")
            # self.api.place_order(SYMBOL, "buy", size=0.001)
        elif predicted < latest_price * (1 - threshold):
            print("Signal: SHORT (sell)")
            # self.api.place_order(SYMBOL, "sell", size=0.001)
        else:
            print("Signal: HOLD")


if __name__ == "__main__":
    api = BitgetAPI(API_KEY, API_SECRET, API_PASSPHRASE)
    bot = TradingBot(api)
    bot.run_once()