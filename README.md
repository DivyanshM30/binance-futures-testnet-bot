# Binance Futures Testnet Trading Bot

A small Python CLI application for placing Binance Futures Testnet orders (USDT-M) with structured code, logging, and validation.

## Features

- Place `MARKET`, `LIMIT`, `STOP_LIMIT`, `TWAP`, and `GRID` orders
- Run `TWAP` orders by splitting a large market order into timed slices
- Run `GRID` orders by placing a ladder of limit orders across a price range
- Support both `BUY` and `SELL`
- Enhanced interactive CLI mode with prompts and validation
- Structured client/API layer and command layer
- Logs requests, responses, and errors to `logs/trading_bot.log`

## Requirements

- Python 3.8+
- `requests`

## Setup

1. Create a Python virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Set environment variables with your Binance Futures testnet credentials:

```powershell
$env:BINANCE_API_KEY = "your_testnet_api_key"
$env:BINANCE_API_SECRET = "your_testnet_secret_key"
```

> Alternatively, you can pass credentials via `--api-key` and `--api-secret` when running the CLI.

4. Optionally set a custom base URL (defaults to Binance Futures testnet):

```powershell
$env:BINANCE_BASE_URL = "https://testnet.binancefuture.com"
```

## Usage

### Place a MARKET order

```powershell
python cli.py --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.001
```

### Place a LIMIT order

```powershell
python cli.py --symbol BTCUSDT --side SELL --order-type LIMIT --quantity 0.001 --price 65000
```

### Place a STOP_LIMIT order

```powershell
python cli.py --symbol BTCUSDT --side SELL --order-type STOP_LIMIT --quantity 0.001 --price 65000 --stop-price 64900
```

### Place a TWAP order

```powershell
python cli.py --symbol BTCUSDT --side BUY --order-type TWAP --quantity 0.005 --slices 5 --interval 15
```

### Place a GRID order

```powershell
python cli.py --symbol BTCUSDT --side BUY --order-type GRID --quantity 0.01 --min-price 62000 --max-price 65000 --slices 5
```

### Run in interactive mode

```powershell
python cli.py --interactive
```

## Output

The CLI prints:

- order request summary
- order response details
- success/failure message

## Logs

All request/response and error details are logged to `logs/trading_bot.log`.

## Assumptions

- Binance Futures testnet credentials are provided through environment variables.
- `MARKET` orders do not require a `price` value.
- `LIMIT` orders use `GTC` time-in-force.
- The application is intentionally lightweight and CLI-focused.

## Author

**Divyansh Mishra**

- B.Tech CSE | Software Developer | Web3 & Trading Systems Enthusiast
- Contact: divyanshm.code@gmail.com
- GitHub: https://github.com/DivyanshM30
