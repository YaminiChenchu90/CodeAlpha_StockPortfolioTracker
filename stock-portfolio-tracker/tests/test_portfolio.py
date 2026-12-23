"""Unit tests for portfolio management, calculations, and predefined stock prices."""

from pathlib import Path

import pytest

from src.portfolio import PortfolioManager
from src.stock_data import PREDEFINED_STOCK_PRICES, get_predefined_name, get_predefined_price
from src.validators import ValidationError


def test_predefined_stock_prices_contains_required_tickers() -> None:
    for ticker in ("AAPL", "TSLA", "GOOG", "MSFT", "AMZN"):
        assert ticker in PREDEFINED_STOCK_PRICES
        assert PREDEFINED_STOCK_PRICES[ticker] > 0
        assert get_predefined_price(ticker.lower()) == PREDEFINED_STOCK_PRICES[ticker]
        assert get_predefined_name(ticker) is not None


def test_add_edit_delete_and_summary_calculations() -> None:
    pm = PortfolioManager()
    pm.add_stock("AAPL", "Apple Inc.", 10, 150.00, 180.00)
    pm.add_stock("MSFT", "Microsoft Corporation", 5, 400.00, 420.00)

    summary = pm.get_summary()
    assert summary["num_stocks"] == 2
    assert summary["total_shares"] == 15.0
    assert summary["total_investment"] == 3500.00
    assert summary["portfolio_value"] == 3900.00
    assert summary["total_gain_loss"] == 400.00
    assert summary["total_return_pct"] == 11.43
    assert summary["top_holding"] == "MSFT"

    df = pm.to_dataframe()
    assert list(df["Symbol"]) == ["AAPL", "MSFT"]
    assert pytest.approx(df["Allocation (%)"].sum(), abs=0.05) == 100.0

    # Edit holding and rename symbol
    pm.update_stock("AAPL", "AAPL", "Apple Inc.", 12, 150.00, 190.00)
    aapl_holding = pm.get_holding("AAPL")
    assert aapl_holding is not None
    assert aapl_holding.quantity == 12.0
    assert aapl_holding.current_value == 2280.0

    # Delete holding
    removed = pm.delete_stock("MSFT")
    assert removed.symbol == "MSFT"
    assert pm.get_summary()["num_stocks"] == 1


def test_duplicate_symbol_rejected_unless_merge_enabled() -> None:
    pm = PortfolioManager()
    pm.add_stock("TSLA", "Tesla, Inc.", 4, 200.00, 240.00)

    with pytest.raises(ValidationError):
        pm.add_stock("TSLA", "Tesla, Inc.", 2, 260.00, 240.00, merge_existing=False)

    merged = pm.add_stock("TSLA", "Tesla, Inc.", 2, 260.00, 240.00, merge_existing=True)
    assert merged.quantity == 6.0
    assert merged.buy_price == 220.00


def test_sync_predefined_prices_and_json_roundtrip(tmp_path: Path) -> None:
    pm = PortfolioManager()
    pm.add_stock("AAPL", "Apple Inc.", 2, 170.00, 175.00)
    pm.add_stock("CUSTOM", "Custom Corp", 3, 50.00, 55.00)

    updated = pm.sync_predefined_prices()
    assert updated == ["AAPL"]
    aapl_holding = pm.get_holding("AAPL")
    custom_holding = pm.get_holding("CUSTOM")
    assert aapl_holding is not None
    assert custom_holding is not None
    assert aapl_holding.current_price == PREDEFINED_STOCK_PRICES["AAPL"]
    assert custom_holding.current_price == 55.00

    json_file = tmp_path / "portfolio.json"
    pm.save_to_json(json_file)
    reloaded = PortfolioManager.load_from_json(json_file)
    assert reloaded.get_summary() == pm.get_summary()


def test_empty_portfolio_summary_and_dataframe() -> None:
    pm = PortfolioManager()
    assert pm.is_empty() is True
    assert pm.to_dataframe().empty is True
    summary = pm.get_summary()
    assert summary["num_stocks"] == 0
    assert summary["total_investment"] == 0.0
    assert summary["portfolio_value"] == 0.0
