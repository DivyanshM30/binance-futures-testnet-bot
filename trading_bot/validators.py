from decimal import Decimal, InvalidOperation


class OrderValidationError(ValueError):
    pass


def validate_symbol(symbol: str) -> str:
    normalized = symbol.strip().upper()
    if not normalized.isalnum() or len(normalized) < 5:
        raise OrderValidationError("symbol must be a valid futures trading pair like BTCUSDT")
    return normalized


def validate_side(side: str) -> str:
    normalized = side.strip().upper()
    if normalized not in {"BUY", "SELL"}:
        raise OrderValidationError("side must be BUY or SELL")
    return normalized


def validate_order_type(order_type: str) -> str:
    normalized = order_type.strip().upper()
    if normalized not in {"MARKET", "LIMIT"}:
        raise OrderValidationError("order type must be MARKET or LIMIT")
    return normalized


def validate_quantity(quantity: str) -> str:
    try:
        qty = Decimal(quantity)
    except (InvalidOperation, ValueError):
        raise OrderValidationError("quantity must be a positive number")
    if qty <= 0:
        raise OrderValidationError("quantity must be greater than zero")
    return format(qty.normalize(), "f")


def validate_price(price: str) -> str:
    try:
        px = Decimal(price)
    except (InvalidOperation, ValueError):
        raise OrderValidationError("price must be a positive number")
    if px <= 0:
        raise OrderValidationError("price must be greater than zero")
    return format(px.normalize(), "f")
