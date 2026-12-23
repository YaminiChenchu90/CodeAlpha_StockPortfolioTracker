"""Predefined stock price dictionary and company metadata."""

from __future__ import annotations

from typing import Any

# Core Python dictionary storing predefined stock prices (USD)
PREDEFINED_STOCK_PRICES: dict[str, float] = {
    "AAPL": 189.50,
    "TSLA": 248.20,
    "GOOG": 176.80,
    "MSFT": 428.40,
    "AMZN": 205.60,
    "NVDA": 135.25,
    "META": 592.10,
    "NFLX": 910.75,
}

# Mapping of predefined stock ticker symbols to full company names
PREDEFINED_STOCK_NAMES: dict[str, str] = {
    "AAPL": "Apple Inc.",
    "TSLA": "Tesla, Inc.",
    "GOOG": "Alphabet Inc.",
    "MSFT": "Microsoft Corporation",
    "AMZN": "Amazon.com, Inc.",
    "NVDA": "NVIDIA Corporation",
    "META": "Meta Platforms, Inc.",
    "NFLX": "Netflix, Inc.",
}


def get_predefined_price(symbol: str) -> float | None:
    """Return the predefined price for a stock symbol, or None if unavailable."""
    return PREDEFINED_STOCK_PRICES.get(symbol.strip().upper())


def get_predefined_name(symbol: str) -> str | None:
    """Return the predefined company name for a stock symbol, or None."""
    return PREDEFINED_STOCK_NAMES.get(symbol.strip().upper())


def get_predefined_stocks_catalog() -> list[dict[str, Any]]:
    """Return a structured list of all predefined stocks and their prices."""
    return [
        {
            "Symbol": symbol,
            "Stock Name": PREDEFINED_STOCK_NAMES.get(symbol, symbol),
            "Predefined Price ($)": price,
        }
        for symbol, price in PREDEFINED_STOCK_PRICES.items()
    ]
