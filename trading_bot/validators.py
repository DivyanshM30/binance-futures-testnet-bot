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
    normalized = order_type.strip().upper().replace("-", "_")
    if normalized not in {"MARKET", "LIMIT", "STOP_LIMIT", "TWAP"}:
        raise OrderValidationError("order type must be MARKET, LIMIT, STOP_LIMIT, or TWAP")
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


def validate_stop_price(price: str) -> str:
    return validate_price(price)


def validate_slices(slices: str) -> int:
    try:
        value = int(slices)
    except ValueError:
        raise OrderValidationError("slices must be a whole number")
    if value <= 0:
        raise OrderValidationError("slices must be greater than zero")
    return value


def validate_interval(interval: str) -> int:
    try:
        value = int(interval)
    except ValueError:
        raise OrderValidationError("interval must be a whole number")
    if value < 0:
        raise OrderValidationError("interval must be zero or greater")
    return value
