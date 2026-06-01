import argparse
import os
import sys
from typing import Any, Dict

from trading_bot.client import BinanceFuturesClient
from trading_bot.logging_config import get_logger, setup_logging
from trading_bot.orders import OrderService
from trading_bot.validators import (
    OrderValidationError,
    validate_grid_prices,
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
    parser.add_argument("--interactive", action="store_true", help="Run the bot in interactive menu mode")
    parser.add_argument("--symbol", help="Trading pair symbol, e.g. BTCUSDT")
    parser.add_argument("--side", help="BUY or SELL")
    parser.add_argument(
        "--order-type",
        help="MARKET, LIMIT, STOP_LIMIT, TWAP, or GRID",
    )
    parser.add_argument("--quantity", help="Order quantity")
    parser.add_argument("--price", help="Limit or Stop-Limit order price")
    parser.add_argument("--stop-price", help="Stop price required for Stop-Limit orders")
    parser.add_argument(
        "--slices",
        help="Number of slices for TWAP or GRID orders",
        default="5",
    )
    parser.add_argument(
        "--interval",
        help="Interval in seconds between TWAP slices",
        default="10",
    )
    parser.add_argument("--min-price", help="Minimum price for GRID orders")
    parser.add_argument("--max-price", help="Maximum price for GRID orders")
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


def prompt_input(prompt: str, validator) -> str:
    while True:
        value = input(f"{prompt}: ").strip()
        try:
            return validator(value)
        except OrderValidationError as exc:
            print(f"Invalid value: {exc}")


def build_interactive_options() -> Dict[str, Any]:
    print("=== Binance Futures Testnet Trading Bot ===")
    symbol = prompt_input("Symbol", validate_symbol)
    side = prompt_input("Side (BUY/SELL)", validate_side)
    order_type = prompt_input("Order type (MARKET/LIMIT/STOP_LIMIT/TWAP/GRID)", validate_order_type)
    quantity = prompt_input("Quantity", validate_quantity)

    options: dict[str, Any] = {
        "symbol": symbol,
        "side": side,
        "order_type": order_type,
        "quantity": quantity,
    }

    if order_type == "LIMIT":
        options["price"] = prompt_input("Limit price", validate_price)
    if order_type == "STOP_LIMIT":
        options["price"] = prompt_input("Limit price", validate_price)
        options["stop_price"] = prompt_input("Stop price", validate_stop_price)
    if order_type == "TWAP":
        options["slices"] = validate_slices(input("TWAP slices (default 5): ").strip() or "5")
        options["interval"] = validate_interval(input("TWAP interval seconds (default 10): ").strip() or "10")
    if order_type == "GRID":
        min_price = input("Grid min price: ").strip()
        max_price = input("Grid max price: ").strip()
        options["min_price"], options["max_price"] = validate_grid_prices(min_price, max_price)
        options["slices"] = validate_slices(input("Grid slices (min 2): ").strip() or "5")

    return options


def main() -> int:
    setup_logging()
    logger = get_logger(__name__)
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.interactive:
            options = build_interactive_options()
            symbol = options["symbol"]
            side = options["side"]
            order_type = options["order_type"]
            quantity = options["quantity"]
            price = options.get("price")
            stop_price = options.get("stop_price")
            slices = options.get("slices")
            interval = options.get("interval")
            min_price = options.get("min_price")
            max_price = options.get("max_price")
        else:
            if not args.symbol or not args.side or not args.order_type or not args.quantity:
                raise OrderValidationError("--symbol, --side, --order-type, and --quantity are required unless running in interactive mode")

            symbol = validate_symbol(args.symbol)
            side = validate_side(args.side)
            order_type = validate_order_type(args.order_type)
            quantity = validate_quantity(args.quantity)
            price = None
            stop_price = None
            slices = None
            interval = None
            min_price = None
            max_price = None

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

            if order_type == "GRID":
                if not args.min_price or not args.max_price:
                    raise OrderValidationError("--min-price and --max-price are required for GRID orders")
                min_price, max_price = validate_grid_prices(args.min_price, args.max_price)
                slices = validate_slices(args.slices)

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
        if min_price and max_price:
            print(f"  min_price: {min_price}")
            print(f"  max_price: {max_price}")
        if slices is not None:
            print(f"  slices: {slices}")
        if interval is not None:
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
            min_price=min_price,
            max_price=max_price,
        )

        if isinstance(response, list):
            for index, item in enumerate(response, start=1):
                print(f"\nSlice {index}")
                print_response(item)
            print("\nComposite order completed successfully.")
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
