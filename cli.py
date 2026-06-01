import argparse
import os
import sys

from trading_bot.client import BinanceFuturesClient
from trading_bot.logging_config import get_logger, setup_logging
from trading_bot.orders import OrderService
from trading_bot.validators import (
    OrderValidationError,
    validate_interval,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
    validate_slices,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place Binance Futures testnet orders from the command line."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair symbol, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument(
        "--order-type",
        required=True,
        help="MARKET, LIMIT, STOP_LIMIT, or TWAP",
    )
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", help="Limit or Stop-Limit order price")
    parser.add_argument("--stop-price", help="Stop price required for Stop-Limit orders")
    parser.add_argument(
        "--slices",
        help="Number of slices for TWAP orders",
        default="5",
    )
    parser.add_argument(
        "--interval",
        help="Interval in seconds between TWAP slices",
        default="10",
    )
    parser.add_argument(
        "--api-key",
        help="Binance API key. If omitted, reads BINANCE_API_KEY from environment.",
    )
    parser.add_argument(
        "--api-secret",
        help="Binance API secret. If omitted, reads BINANCE_API_SECRET from environment.",
    )
    parser.add_argument(
        "--base-url",
        default=os.getenv("BINANCE_BASE_URL", "https://testnet.binancefuture.com"),
        help="Binance Futures REST endpoint. Defaults to the testnet URL.",
    )
    return parser


def print_response(response: dict) -> None:
    print("\nOrder response details")
    print(f"  orderId: {response.get('orderId')}")
    print(f"  status: {response.get('status')}")
    print(f"  executedQty: {response.get('executedQty')}")
    print(f"  avgPrice: {response.get('avgPrice')}")
    print(f"  origQty: {response.get('origQty')}")
    print(f"  type: {response.get('type')}")
    print(f"  side: {response.get('side')}")


def main() -> int:
    setup_logging()
    logger = get_logger(__name__)
    parser = build_parser()
    args = parser.parse_args()

    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)
        price = None
        stop_price = None
        slices = None
        interval = None

        if order_type == "LIMIT":
            if not args.price:
                raise OrderValidationError("--price is required for LIMIT orders")
            price = validate_price(args.price)

        if order_type == "STOP_LIMIT":
            if not args.price or not args.stop_price:
                raise OrderValidationError("--price and --stop-price are required for STOP_LIMIT orders")
            price = validate_price(args.price)
            stop_price = validate_stop_price(args.stop_price)

        if order_type == "TWAP":
            slices = validate_slices(args.slices)
            interval = validate_interval(args.interval)

        api_key = args.api_key or os.getenv("BINANCE_API_KEY")
        secret_key = args.api_secret or os.getenv("BINANCE_API_SECRET")
        if not api_key or not secret_key:
            raise RuntimeError(
                "API credentials must be set via --api-key/--api-secret or BINANCE_API_KEY/BINANCE_API_SECRET."
            )

        client = BinanceFuturesClient(api_key, secret_key, base_url=args.base_url)
        order_service = OrderService(client)

        print("Order request summary")
        print(f"  symbol: {symbol}")
        print(f"  side: {side}")
        print(f"  order_type: {order_type}")
        print(f"  quantity: {quantity}")
        if price:
            print(f"  price: {price}")
        if stop_price:
            print(f"  stop_price: {stop_price}")
        if order_type == "TWAP":
            print(f"  slices: {slices}")
            print(f"  interval: {interval}")
        print(f"  base_url: {args.base_url}")

        response = order_service.create_order(
            symbol,
            side,
            order_type,
            quantity,
            price=price,
            stop_price=stop_price,
            slices=slices,
            interval=interval,
        )

        if isinstance(response, list):
            for index, item in enumerate(response, start=1):
                print(f"\nTWAP slice {index}")
                print_response(item)
            print("\nTWAP order completed successfully.")
            return 0

        print_response(response)
        if response.get("orderId"):
            print("\nOrder placed successfully.")
            return 0
        print("\nOrder request completed but Binance did not return an orderId.")
        return 1

    except OrderValidationError as exc:
        logger.error("Validation error: %s", exc)
        print(f"Input error: {exc}", file=sys.stderr)
        return 2
    except RuntimeError as exc:
        logger.error("Execution error: %s", exc)
        print(f"Error: {exc}", file=sys.stderr)
        return 3
    except Exception as exc:
        logger.exception("Unexpected error")
        print(f"Unexpected error: {exc}", file=sys.stderr)
        return 4


if __name__ == "__main__":
    raise SystemExit(main())
