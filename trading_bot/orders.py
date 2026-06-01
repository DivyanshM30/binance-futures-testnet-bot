import time
from typing import Any, Dict, List, Optional

from trading_bot.client import BinanceFuturesClient
from trading_bot.validators import OrderValidationError


class OrderService:
    def __init__(self, client: BinanceFuturesClient):
        self.client = client

    def create_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: Optional[str] = None,
        stop_price: Optional[str] = None,
        slices: Optional[int] = None,
        interval: Optional[int] = None,
    ) -> Any:
        if order_type == "LIMIT":
            if price is None:
                raise OrderValidationError("Limit orders require a price")
            return self.client.place_order(symbol, side, order_type, quantity, price)

        if order_type == "STOP_LIMIT":
            if price is None or stop_price is None:
                raise OrderValidationError("Stop-Limit orders require both price and stop price")
            return self.client.place_order(symbol, side, order_type, quantity, price, stop_price)

        if order_type == "TWAP":
            if slices is None or slices <= 0:
                raise OrderValidationError("TWAP orders require a positive number of slices")
            if interval is None or interval < 0:
                raise OrderValidationError("TWAP orders require a non-negative interval")
            return self._execute_twap(symbol, side, quantity, slices, interval)

        if order_type == "MARKET":
            return self.client.place_order(symbol, side, order_type, quantity)

        raise OrderValidationError(f"Unsupported order type: {order_type}")

    def _execute_twap(
        self,
        symbol: str,
        side: str,
        quantity: str,
        slices: int,
        interval: int,
    ) -> List[Dict]:
        order_qty = float(quantity) / slices
        responses: List[Dict] = []
        for index in range(slices):
            response = self.client.place_order(symbol, side, "MARKET", format(order_qty, "f"))
            responses.append(response)
            if index < slices - 1 and interval > 0:
                time.sleep(interval)
        return responses
