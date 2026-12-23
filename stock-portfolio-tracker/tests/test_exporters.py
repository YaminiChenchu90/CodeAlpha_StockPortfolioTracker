"""Unit tests for CSV and TXT portfolio exporters."""

from datetime import datetime

from src.exporters import export_to_csv, export_to_txt
from src.portfolio import PortfolioManager


def test_export_to_csv_contains_headers_and_rows() -> None:
    pm = PortfolioManager()
    pm.add_stock("AAPL", "Apple Inc.", 5, 170.00, 189.50)
    pm.add_stock("GOOG", "Alphabet Inc.", 4, 160.00, 176.80)

    csv_text = export_to_csv(pm.to_dataframe()).decode("utf-8")
    lines = csv_text.strip().splitlines()
    assert len(lines) == 3
    assert "Symbol,Stock Name,Quantity,Buy Price ($)" in lines[0]
    assert "AAPL,Apple Inc.,5.0,170.0,189.5" in lines[1]


def test_export_to_txt_formats_summary_and_holdings() -> None:
    pm = PortfolioManager()
    pm.add_stock("MSFT", "Microsoft Corporation", 3, 400.00, 428.40)

    report = export_to_txt(
        pm.to_dataframe(),
        pm.get_summary(),
        generated_at=datetime(2026, 12, 17, 12, 0, 0),
    )
    assert "STOCK PORTFOLIO TRACKER - PORTFOLIO SUMMARY REPORT" in report
    assert "Generated At: 2026-12-17 12:00:00" in report
    assert "MSFT" in report
    assert "$1,200.00" in report
    assert "$1,285.20" in report


def test_export_to_txt_handles_empty_portfolio() -> None:
    pm = PortfolioManager()
    report = export_to_txt(pm.to_dataframe(), pm.get_summary())
    assert "No stocks currently in portfolio." in report
