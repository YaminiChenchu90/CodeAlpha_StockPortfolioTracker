"""Export utilities for generating CSV and formatted TXT portfolio reports."""

from __future__ import annotations

from datetime import datetime
from typing import Any

import pandas as pd


def export_to_csv(df: pd.DataFrame) -> bytes:
    """Serialize the portfolio DataFrame into UTF-8 CSV bytes."""
    return df.to_csv(index=False).encode("utf-8")


def export_to_txt(
    df: pd.DataFrame,
    summary: dict[str, Any],
    generated_at: datetime | None = None,
) -> str:
    """Generate a formatted, human-readable TXT portfolio statement."""
    timestamp = (generated_at or datetime.now()).strftime("%Y-%m-%d %H:%M:%S")
    divider = "=" * 96
    sub_divider = "-" * 96

    lines = [
        divider,
        "STOCK PORTFOLIO TRACKER - PORTFOLIO SUMMARY REPORT",
        f"Generated At: {timestamp}",
        divider,
        "",
        "PORTFOLIO OVERVIEW",
        sub_divider,
        f"Total Distinct Stocks : {summary.get('num_stocks', 0)}",
        f"Total Shares Held     : {summary.get('total_shares', 0):,.4g}",
        f"Total Investment      : ${summary.get('total_investment', 0.0):,.2f}",
        f"Current Portfolio Val : ${summary.get('portfolio_value', 0.0):,.2f}",
        (
            f"Net Gain / Loss       : ${summary.get('total_gain_loss', 0.0):+,.2f} "
            f"({summary.get('total_return_pct', 0.0):+.2f}%)"
        ),
        f"Largest Holding       : {summary.get('top_holding') or 'N/A'}",
        f"Best Performer        : {summary.get('best_performer') or 'N/A'}",
        "",
        "INDIVIDUAL STOCK HOLDINGS",
        sub_divider,
    ]

    if df.empty:
        lines.append("No stocks currently in portfolio.")
    else:
        header = (
            f"{'Symbol':<8} {'Company Name':<22} {'Qty':>8} "
            f"{'Buy($)':>10} {'Curr($)':>10} {'Invested($)':>13} "
            f"{'Value($)':>13} {'Return':>9}"
        )
        lines.append(header)
        lines.append(sub_divider)

        for _, row in df.iterrows():
            name = str(row["Stock Name"])
            if len(name) > 21:
                name = name[:18] + "..."
            lines.append(
                f"{str(row['Symbol']):<8} "
                f"{name:<22} "
                f"{float(row['Quantity']):>8.2f} "
                f"{float(row['Buy Price ($)']):>10,.2f} "
                f"{float(row['Current Price ($)']):>10,.2f} "
                f"{float(row['Investment ($)']):>13,.2f} "
                f"{float(row['Current Value ($)']):>13,.2f} "
                f"{float(row['Return (%)']):>+8.2f}%"
            )

    lines.extend(["", divider, "End of Report", divider])
    return "\n".join(lines)
