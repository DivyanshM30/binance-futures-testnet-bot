from typing import Dict, Optional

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
    ) -> Dict:
        if order_type == "LIMIT" and price is None:
            raise OrderValidationError("Limit orders require a price")

        return self.client.place_order(symbol, side, order_type, quantity, price)
