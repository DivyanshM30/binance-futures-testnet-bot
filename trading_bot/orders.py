from decimal import Decimal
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
        min_price: Optional[str] = None,
        max_price: Optional[str] = None,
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

        if order_type == "GRID":
            if min_price is None or max_price is None:
                raise OrderValidationError("GRID orders require both min_price and max_price")
            if slices is None or slices <= 1:
                raise OrderValidationError("GRID orders require at least 2 slices")
            return self._execute_grid(symbol, side, quantity, min_price, max_price, slices)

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
        total_qty = Decimal(quantity)
        per_slice_qty = total_qty / Decimal(slices)
        responses: List[Dict] = []
        for index in range(slices):
            response = self.client.place_order(
                symbol,
                side,
                "MARKET",
                format(per_slice_qty.normalize(), "f"),
            )
            responses.append(response)
            if index < slices - 1 and interval > 0:
                time.sleep(interval)
        return responses

    def _execute_grid(
        self,
        symbol: str,
        side: str,
        quantity: str,
        min_price: str,
        max_price: str,
        slices: int,
    ) -> List[Dict]:
        total_qty = Decimal(quantity)
        per_order_qty = total_qty / Decimal(slices)
        min_price_value = Decimal(min_price)
        max_price_value = Decimal(max_price)
        step = (max_price_value - min_price_value) / Decimal(slices - 1)
        responses: List[Dict] = []

        for index in range(slices):
            limit_price = min_price_value + (step * Decimal(index))
            response = self.client.place_order(
                symbol,
                side,
                "LIMIT",
                format(per_order_qty.normalize(), "f"),
                format(limit_price.normalize(), "f"),
            )
            responses.append(response)
        return responses
