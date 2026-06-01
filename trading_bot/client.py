import hashlib
import hmac
import logging
import time
from typing import Dict, Optional

import requests

from trading_bot.logging_config import get_logger

logger = get_logger(__name__)

DEFAULT_TESTNET_URL = "https://testnet.binancefuture.com"


class BinanceFuturesClient:
    def __init__(self, api_key: str, secret_key: str, base_url: str = DEFAULT_TESTNET_URL):
        self.api_key = api_key
        self.secret_key = secret_key.encode("utf-8")
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({"X-MBX-APIKEY": self.api_key})

    def _sign(self, params: Dict[str, str]) -> str:
        query_string = "&".join([f"{key}={params[key]}" for key in sorted(params)])
        return hmac.new(self.secret_key, query_string.encode("utf-8"), hashlib.sha256).hexdigest()

    def get_price(self, symbol: str) -> str:
        path = "/fapi/v1/ticker/price"
        params = {"symbol": symbol}
        url = f"{self.base_url}{path}"

        try:
            logger.info("PRICE %s %s", url, params)
            response = self.session.get(url, params=params, timeout=15)
            response.raise_for_status()
            data = response.json()
            logger.info("PRICE_RECV %s", data)
            return data["price"]
        except requests.exceptions.RequestException as exc:
            message = f"Network or HTTP error while fetching symbol price: {exc}"
            logger.exception(message)
            raise RuntimeError(message) from exc
        except ValueError as exc:
            message = f"Received invalid JSON response for ticker price: {exc}"
            logger.exception(message)
            raise RuntimeError(message) from exc

    def _post(self, path: str, params: Dict[str, str]) -> Dict:
        url = f"{self.base_url}{path}"
        try:
            logger.info("SEND %s %s", url, params)
            response = self.session.post(url, params=params, timeout=15)
            response.raise_for_status()
            data = response.json()
            logger.info("RECV %s", data)
            return data
        except requests.exceptions.RequestException as exc:
            message = f"Network or HTTP error while calling Binance Futures API: {exc}"
            logger.exception(message)
            raise RuntimeError(message) from exc
        except ValueError as exc:
            message = f"Received invalid JSON response from Binance Futures API: {exc}"
            logger.exception(message)
            raise RuntimeError(message) from exc

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: Optional[str] = None,
        stop_price: Optional[str] = None,
    ) -> Dict:
        path = "/fapi/v1/order"
        params = {
            "symbol": symbol,
            "side": side,
            "quantity": quantity,
            "timestamp": str(int(time.time() * 1000)),
            "newOrderRespType": "RESULT",
        }

        if order_type == "MARKET":
            params["type"] = "MARKET"
        elif order_type == "LIMIT":
            if price is None:
                raise ValueError("PRICE is required for LIMIT orders")
            params.update({"type": "LIMIT", "price": price, "timeInForce": "GTC"})
        elif order_type == "STOP_LIMIT":
            if price is None or stop_price is None:
                raise ValueError("price and stop_price are required for STOP_LIMIT orders")
            params.update(
                {
                    "type": "STOP",
                    "price": price,
                    "stopPrice": stop_price,
                    "timeInForce": "GTC",
                }
            )
        else:
            raise ValueError(f"Unsupported order type: {order_type}")

        params["signature"] = self._sign(params)
        return self._post(path, params)
