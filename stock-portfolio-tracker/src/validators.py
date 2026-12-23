"""Input validation utilities for the Stock Portfolio Tracker."""

from __future__ import annotations

import math
import re
from typing import Any

SYMBOL_PATTERN = re.compile(r"^[A-Z0-9](?:[A-Z0-9.\-]{0,8}[A-Z0-9])?$")
MAX_QUANTITY = 1_000_000_000.0
MAX_PRICE = 10_000_000.0


class ValidationError(ValueError):
    """Raised when user-supplied portfolio input fails validation."""


def _parse_positive_number(raw_value: object, field_name: str, max_value: float) -> float:
    """Parse and validate a finite positive numeric value."""
    if isinstance(raw_value, bool) or raw_value is None:
        raise ValidationError(f"{field_name} must be a valid positive number.")

    if isinstance(raw_value, str):
        cleaned = raw_value.strip().replace(",", "")
        if not cleaned:
            raise ValidationError(f"{field_name} is required.")
        try:
            value = float(cleaned)
        except ValueError as exc:
            raise ValidationError(f"{field_name} must be a valid number.") from exc
    elif isinstance(raw_value, (int, float)):
        value = float(raw_value)
    else:
        raise ValidationError(f"{field_name} must be a valid number.")

    if not math.isfinite(value):
        raise ValidationError(f"{field_name} must be a finite number.")
    if value <= 0:
        raise ValidationError(f"{field_name} must be greater than 0.")
    if value > max_value:
        raise ValidationError(f"{field_name} cannot exceed {max_value:,.0f}.")

    return value


def validate_symbol(symbol: object) -> str:
    """Validate and normalize a stock ticker symbol (e.g., AAPL, BRK.B)."""
    if not isinstance(symbol, str):
        raise ValidationError("Stock symbol must be text.")

    normalized = symbol.strip().upper()
    if not normalized:
        raise ValidationError("Stock symbol cannot be empty.")
    if len(normalized) > 10:
        raise ValidationError("Stock symbol must be 10 characters or fewer.")
    if not SYMBOL_PATTERN.match(normalized):
        raise ValidationError(
            "Stock symbol may only contain letters, numbers, '.' or '-', "
            "and must start and end with a letter or number."
        )
    return normalized


def validate_stock_name(name: object) -> str:
    """Validate and normalize a company or stock name."""
    if not isinstance(name, str):
        raise ValidationError("Stock name must be text.")

    normalized = " ".join(name.strip().split())
    if not normalized:
        raise ValidationError("Stock name cannot be empty.")
    if len(normalized) < 2:
        raise ValidationError("Stock name must be at least 2 characters long.")
    if len(normalized) > 80:
        raise ValidationError("Stock name must be 80 characters or fewer.")
    return normalized


def validate_quantity(quantity: object) -> float:
    """Validate share quantity (supports fractional or whole positive shares)."""
    value = _parse_positive_number(quantity, "Quantity", MAX_QUANTITY)
    return round(value, 4)


def validate_price(price: object, field_name: str = "Stock price") -> float:
    """Validate a positive stock price in USD."""
    value = _parse_positive_number(price, field_name, MAX_PRICE)
    return round(value, 2)


def validate_holding_input(
    symbol: object,
    name: object,
    quantity: object,
    buy_price: object,
    current_price: object | None = None,
) -> dict[str, Any]:
    """Validate all fields for a stock holding and return normalized values."""
    clean_symbol = validate_symbol(symbol)
    clean_name = validate_stock_name(name)
    clean_quantity = validate_quantity(quantity)
    clean_buy_price = validate_price(buy_price, field_name="Buy price")

    if current_price is None or (isinstance(current_price, str) and not current_price.strip()):
        clean_current_price = clean_buy_price
    else:
        clean_current_price = validate_price(current_price, field_name="Current price")

    return {
        "symbol": clean_symbol,
        "name": clean_name,
        "quantity": clean_quantity,
        "buy_price": clean_buy_price,
        "current_price": clean_current_price,
    }
