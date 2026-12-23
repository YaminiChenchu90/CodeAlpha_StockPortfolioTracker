"""Unit tests for input validation utilities."""

import math

import pytest

from src.validators import (
    ValidationError,
    validate_holding_input,
    validate_price,
    validate_quantity,
    validate_stock_name,
    validate_symbol,
)


def test_validate_symbol_normalizes_and_accepts_valid_tickers() -> None:
    assert validate_symbol(" aapl ") == "AAPL"
    assert validate_symbol("brk.b") == "BRK.B"
    assert validate_symbol("BF-B") == "BF-B"


@pytest.mark.parametrize("bad_symbol", ["", "   ", "TOOLONGTICKER", ".AAPL", "AAPL-", "AA$PL", None, 123])
def test_validate_symbol_rejects_invalid_inputs(bad_symbol: object) -> None:
    with pytest.raises(ValidationError):
        validate_symbol(bad_symbol)


def test_validate_stock_name_normalizes_whitespace() -> None:
    assert validate_stock_name("  Apple   Inc. ") == "Apple Inc."


@pytest.mark.parametrize("bad_name", ["", " ", "A", "X" * 81, 42])
def test_validate_stock_name_rejects_invalid_inputs(bad_name: object) -> None:
    with pytest.raises(ValidationError):
        validate_stock_name(bad_name)


@pytest.mark.parametrize(
    ("raw_qty", "expected"),
    [(10, 10.0), ("2.5", 2.5), ("1,250", 1250.0)],
)
def test_validate_quantity_valid(raw_qty: object, expected: float) -> None:
    assert validate_quantity(raw_qty) == expected


@pytest.mark.parametrize("bad_qty", [0, -5, "0", "-1.2", "abc", "", None, True, math.nan, math.inf])
def test_validate_quantity_rejects_invalid(bad_qty: object) -> None:
    with pytest.raises(ValidationError):
        validate_quantity(bad_qty)


@pytest.mark.parametrize("bad_price", [0, -10.5, "free", "", None, False, math.nan, 100_000_000])
def test_validate_price_rejects_invalid(bad_price: object) -> None:
    with pytest.raises(ValidationError):
        validate_price(bad_price)


def test_validate_holding_input_defaults_current_price_to_buy_price() -> None:
    result = validate_holding_input("nvda", "NVIDIA Corp", "5", "120.50")
    assert result == {
        "symbol": "NVDA",
        "name": "NVIDIA Corp",
        "quantity": 5.0,
        "buy_price": 120.5,
        "current_price": 120.5,
    }
