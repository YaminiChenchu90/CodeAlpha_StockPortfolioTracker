"""Portfolio data model, CRUD operations, and financial calculations."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any

import pandas as pd

from src.stock_data import PREDEFINED_STOCK_PRICES
from src.validators import ValidationError, validate_holding_input, validate_symbol


@dataclass
class StockHolding:
    """Represents a single stock position inside the user's portfolio."""

    symbol: str
    name: str
    quantity: float
    buy_price: float
    current_price: float

    @property
    def investment_value(self) -> float:
        """Total cost basis invested in this stock."""
        return round(self.quantity * self.buy_price, 2)

    @property
    def current_value(self) -> float:
        """Current market value of this stock holding."""
        return round(self.quantity * self.current_price, 2)

    @property
    def gain_loss(self) -> float:
        """Unrealized profit or loss in USD."""
        return round(self.current_value - self.investment_value, 2)

    @property
    def return_pct(self) -> float:
        """Percentage return relative to investment cost."""
        if self.investment_value <= 0:
            return 0.0
        return round((self.gain_loss / self.investment_value) * 100.0, 2)


class PortfolioManager:
    """Manages stock holdings, calculations, and persistence."""

    COLUMNS = [
        "Symbol",
        "Stock Name",
        "Quantity",
        "Buy Price ($)",
        "Current Price ($)",
        "Investment ($)",
        "Current Value ($)",
        "Gain / Loss ($)",
        "Return (%)",
        "Allocation (%)",
    ]

    def __init__(self, holdings: list[StockHolding] | None = None) -> None:
        self._holdings: dict[str, StockHolding] = {}
        if holdings:
            for item in holdings:
                self._holdings[item.symbol] = item

    @property
    def holdings(self) -> list[StockHolding]:
        """Return all holdings in insertion order."""
        return list(self._holdings.values())

    def is_empty(self) -> bool:
        """Return True when the portfolio contains no holdings."""
        return len(self._holdings) == 0

    def get_holding(self, symbol: str) -> StockHolding | None:
        """Retrieve a holding by ticker symbol."""
        clean_symbol = validate_symbol(symbol)
        return self._holdings.get(clean_symbol)

    def add_stock(
        self,
        symbol: object,
        name: object,
        quantity: object,
        buy_price: object,
        current_price: object | None = None,
        merge_existing: bool = False,
    ) -> StockHolding:
        """Validate and add a new stock (or merge into an existing position)."""
        validated = validate_holding_input(
            symbol=symbol,
            name=name,
            quantity=quantity,
            buy_price=buy_price,
            current_price=current_price,
        )
        sym = str(validated["symbol"])

        if sym in self._holdings:
            if not merge_existing:
                raise ValidationError(
                    f"Stock '{sym}' already exists in your portfolio. "
                    "Use 'Manage Holdings' to edit it or enable 'Merge with existing position'."
                )
            existing = self._holdings[sym]
            new_qty = round(existing.quantity + float(validated["quantity"]), 4)
            total_cost = (existing.quantity * existing.buy_price) + (
                float(validated["quantity"]) * float(validated["buy_price"])
            )
            weighted_buy_price = round(total_cost / new_qty, 2)
            merged = StockHolding(
                symbol=sym,
                name=str(validated["name"]),
                quantity=new_qty,
                buy_price=weighted_buy_price,
                current_price=float(validated["current_price"]),
            )
            self._holdings[sym] = merged
            return merged

        holding = StockHolding(
            symbol=sym,
            name=str(validated["name"]),
            quantity=float(validated["quantity"]),
            buy_price=float(validated["buy_price"]),
            current_price=float(validated["current_price"]),
        )
        self._holdings[sym] = holding
        return holding

    def update_stock(
        self,
        original_symbol: str,
        symbol: object,
        name: object,
        quantity: object,
        buy_price: object,
        current_price: object | None = None,
    ) -> StockHolding:
        """Update an existing stock holding, supporting symbol renames safely."""
        clean_original = validate_symbol(original_symbol)
        if clean_original not in self._holdings:
            raise ValidationError(f"Stock '{clean_original}' was not found in the portfolio.")

        validated = validate_holding_input(
            symbol=symbol,
            name=name,
            quantity=quantity,
            buy_price=buy_price,
            current_price=current_price,
        )
        new_symbol = str(validated["symbol"])

        if new_symbol != clean_original and new_symbol in self._holdings:
            raise ValidationError(
                f"Cannot rename '{clean_original}' to '{new_symbol}' because "
                f"'{new_symbol}' is already in the portfolio."
            )

        updated = StockHolding(
            symbol=new_symbol,
            name=str(validated["name"]),
            quantity=float(validated["quantity"]),
            buy_price=float(validated["buy_price"]),
            current_price=float(validated["current_price"]),
        )

        # Preserve order when symbol stays the same, or replace cleanly on rename
        if new_symbol == clean_original:
            self._holdings[clean_original] = updated
        else:
            rebuilt: dict[str, StockHolding] = {}
            for key, value in self._holdings.items():
                if key == clean_original:
                    rebuilt[new_symbol] = updated
                else:
                    rebuilt[key] = value
            self._holdings = rebuilt

        return updated

    def delete_stock(self, symbol: str) -> StockHolding:
        """Remove a stock holding by symbol and return the removed record."""
        clean_symbol = validate_symbol(symbol)
        if clean_symbol not in self._holdings:
            raise ValidationError(f"Stock '{clean_symbol}' was not found in the portfolio.")
        return self._holdings.pop(clean_symbol)

    def clear(self) -> None:
        """Remove all holdings from the portfolio."""
        self._holdings.clear()

    def sync_predefined_prices(
        self, price_map: dict[str, float] | None = None
    ) -> list[str]:
        """Update current prices for holdings present in the predefined dictionary."""
        prices = price_map if price_map is not None else PREDEFINED_STOCK_PRICES
        updated_symbols: list[str] = []
        for sym, holding in self._holdings.items():
            if sym in prices:
                holding.current_price = round(float(prices[sym]), 2)
                updated_symbols.append(sym)
        return updated_symbols

    def to_dataframe(self) -> pd.DataFrame:
        """Convert portfolio holdings into an analytical Pandas DataFrame."""
        if not self._holdings:
            return pd.DataFrame(columns=self.COLUMNS)

        total_value = sum(item.current_value for item in self._holdings.values())
        rows: list[dict[str, Any]] = []
        for item in self._holdings.values():
            allocation = (
                round((item.current_value / total_value) * 100.0, 2)
                if total_value > 0
                else 0.0
            )
            rows.append(
                {
                    "Symbol": item.symbol,
                    "Stock Name": item.name,
                    "Quantity": item.quantity,
                    "Buy Price ($)": item.buy_price,
                    "Current Price ($)": item.current_price,
                    "Investment ($)": item.investment_value,
                    "Current Value ($)": item.current_value,
                    "Gain / Loss ($)": item.gain_loss,
                    "Return (%)": item.return_pct,
                    "Allocation (%)": allocation,
                }
            )
        return pd.DataFrame(rows, columns=self.COLUMNS)

    def get_summary(self) -> dict[str, Any]:
        """Calculate overall portfolio metrics and highlights."""
        if not self._holdings:
            return {
                "num_stocks": 0,
                "total_shares": 0.0,
                "total_investment": 0.0,
                "portfolio_value": 0.0,
                "total_gain_loss": 0.0,
                "total_return_pct": 0.0,
                "top_holding": None,
                "best_performer": None,
            }

        holdings_list = self.holdings
        total_investment = round(sum(h.investment_value for h in holdings_list), 2)
        portfolio_value = round(sum(h.current_value for h in holdings_list), 2)
        total_gain_loss = round(portfolio_value - total_investment, 2)
        total_return_pct = (
            round((total_gain_loss / total_investment) * 100.0, 2)
            if total_investment > 0
            else 0.0
        )
        total_shares = round(sum(h.quantity for h in holdings_list), 4)
        top_holding = max(holdings_list, key=lambda h: h.current_value)
        best_performer = max(holdings_list, key=lambda h: h.return_pct)

        return {
            "num_stocks": len(holdings_list),
            "total_shares": total_shares,
            "total_investment": total_investment,
            "portfolio_value": portfolio_value,
            "total_gain_loss": total_gain_loss,
            "total_return_pct": total_return_pct,
            "top_holding": top_holding.symbol,
            "best_performer": f"{best_performer.symbol} ({best_performer.return_pct:+.2f}%)",
        }

    def to_records(self) -> list[dict[str, Any]]:
        """Serialize holdings as a list of plain dictionaries."""
        return [asdict(item) for item in self._holdings.values()]

    @classmethod
    def from_records(cls, records: list[dict[str, Any]]) -> PortfolioManager:
        """Build a validated PortfolioManager from raw dictionary records."""
        manager = cls()
        if not isinstance(records, list):
            raise ValidationError("Portfolio data must be a list of stock records.")

        for idx, record in enumerate(records, start=1):
            if not isinstance(record, dict):
                raise ValidationError(f"Record #{idx} is invalid: expected an object.")
            manager.add_stock(
                symbol=record.get("symbol", ""),
                name=record.get("name", ""),
                quantity=record.get("quantity"),
                buy_price=record.get("buy_price"),
                current_price=record.get("current_price"),
                merge_existing=False,
            )
        return manager

    @classmethod
    def load_from_json(cls, file_path: str | Path) -> PortfolioManager:
        """Load portfolio holdings from a JSON file."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Portfolio data file not found: {path}")

        try:
            raw_text = path.read_text(encoding="utf-8")
            data = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            raise ValidationError(f"Malformed JSON in {path.name}: {exc}") from exc

        return cls.from_records(data)

    def save_to_json(self, file_path: str | Path) -> None:
        """Persist portfolio holdings to a JSON file."""
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(self.to_records(), indent=2),
            encoding="utf-8",
        )
