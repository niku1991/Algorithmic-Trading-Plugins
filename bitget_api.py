import time
import hmac
import hashlib
import json
from typing import Any, Dict
from urllib.parse import urlencode

import requests


class BitgetAPI:
    """Lightweight wrapper around Bitget REST API suitable for futures trading bots."""

    def __init__(self, api_key: str, secret: str, passphrase: str, base_url: str = "https://api.bitget.com"):
        self.api_key = api_key
        self.secret = secret
        self.passphrase = passphrase
        self.base_url = base_url.rstrip("/")

    # ---------------------------------------------------------------------
    # Internal helpers
    # ---------------------------------------------------------------------
    def _timestamp(self) -> str:
        """Bitget requires the timestamp in milliseconds as a string."""
        return str(int(time.time() * 1000))

    def _sign(self, method: str, path: str, timestamp: str, body: str = "") -> str:
        payload = f"{timestamp}{method.upper()}{path}{body}"
        signature = hmac.new(self.secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
        return signature

    def _headers(self, method: str, path: str, body: str = "") -> Dict[str, str]:
        ts = self._timestamp()
        sign = self._sign(method, path, ts, body)
        return {
            "ACCESS-KEY": self.api_key,
            "ACCESS-SIGN": sign,
            "ACCESS-TIMESTAMP": ts,
            "ACCESS-PASSPHRASE": self.passphrase,
            "Content-Type": "application/json",
        }

    def _request(self, method: str, path: str, *, params: Dict[str, Any] | None = None, data: Dict[str, Any] | None = None):
        body = json.dumps(data) if data else ""
        url_path = path if path.startswith("/") else f"/{path}"
        url = f"{self.base_url}{url_path}"
        if params:
            url += "?" + urlencode(params)
        headers = self._headers(method, url_path, body)
        response = requests.request(method, url, headers=headers, data=body)
        response.raise_for_status()
        return response.json()

    # ---------------------------------------------------------------------
    # Public REST endpoints
    # ---------------------------------------------------------------------
    def get_candles(self, symbol: str, granularity: int = 60, limit: int = 300):
        """Fetch recent candles for a symbol.

        Args:
            symbol: e.g. "BTCUSDT".
            granularity: Candle size in seconds (Bitget uses seconds).
            limit: Number of candles to return.
        """
        path = "/api/v2/market/candles"
        params = {"symbol": symbol, "granularity": granularity, "limit": limit}
        return self._request("GET", path, params=params)

    def place_order(self, symbol: str, side: str, size: float, price: float | None = None):
        """Submit a futures order (market or limit)."""
        path = "/api/v2/futures/order"
        data = {
            "symbol": symbol,
            "side": side,  # "buy" or "sell"
            "size": size,
            "type": "limit" if price else "market",
            "price": price,
        }
        return self._request("POST", path, data=data)