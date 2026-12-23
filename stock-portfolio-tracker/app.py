"""Stock Portfolio Tracker - Main Streamlit Application."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.exporters import export_to_csv, export_to_txt
from src.portfolio import PortfolioManager
from src.stock_data import (
    PREDEFINED_STOCK_NAMES,
    PREDEFINED_STOCK_PRICES,
    get_predefined_name,
    get_predefined_price,
    get_predefined_stocks_catalog,
)
from src.validators import ValidationError

SAMPLE_DATA_PATH = Path(__file__).parent / "data" / "sample_portfolio.json"

st.set_page_config(
    page_title="Stock Portfolio Tracker",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_custom_css() -> None:
    """Apply modern, responsive dashboard styling."""
    st.markdown(
        """
        <style>
        .main .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2.5rem;
            max-width: 1280px;
        }
        .hero-banner {
            background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 60%, #2563EB 100%);
            color: #FFFFFF;
            padding: 1.5rem 1.75rem;
            border-radius: 16px;
            margin-bottom: 1.5rem;
            box-shadow: 0 10px 25px -10px rgba(30, 58, 138, 0.45);
        }
        .hero-banner h1 {
            margin: 0;
            font-size: 1.75rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: #FFFFFF;
        }
        .hero-banner p {
            margin: 0.4rem 0 0 0;
            font-size: 0.96rem;
            color: #DBEAFE;
        }
        .kpi-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            padding: 1.1rem 1.25rem;
            box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
            height: 100%;
        }
        .kpi-label {
            font-size: 0.78rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #64748B;
            margin-bottom: 0.35rem;
        }
        .kpi-value {
            font-size: 1.6rem;
            font-weight: 700;
            color: #0F172A;
            line-height: 1.2;
        }
        .kpi-sub {
            margin-top: 0.4rem;
            font-size: 0.84rem;
            font-weight: 500;
            color: #475569;
        }
        .kpi-positive {
            color: #059669;
        }
        .kpi-negative {
            color: #DC2626;
        }
        .section-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            padding: 1.15rem 1.25rem;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
            margin-bottom: 1rem;
        }
        .sidebar-brand {
            padding: 0.5rem 0 0.75rem 0;
            border-bottom: 1px solid #E2E8F0;
            margin-bottom: 1rem;
        }
        .sidebar-brand h2 {
            margin: 0;
            font-size: 1.2rem;
            font-weight: 700;
            color: #0F172A;
        }
        .sidebar-brand span {
            font-size: 0.82rem;
            color: #64748B;
        }
        @media (max-width: 768px) {
            .hero-banner h1 {
                font-size: 1.35rem;
            }
            .kpi-value {
                font-size: 1.3rem;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def init_session_state() -> None:
    """Initialize portfolio state from sample data on first run."""
    if "portfolio" not in st.session_state:
        if SAMPLE_DATA_PATH.exists():
            try:
                st.session_state.portfolio = PortfolioManager.load_from_json(SAMPLE_DATA_PATH)
            except (ValidationError, OSError):
                st.session_state.portfolio = PortfolioManager()
        else:
            st.session_state.portfolio = PortfolioManager()

    if "nav_page" not in st.session_state:
        st.session_state.nav_page = "Dashboard"


def get_portfolio() -> PortfolioManager:
    """Return the active PortfolioManager instance from session state."""
    return st.session_state.portfolio


def render_kpi_cards(summary: dict[str, Any]) -> None:
    """Render responsive summary cards for investment, stocks, value, and P/L."""
    total_investment = float(summary["total_investment"])
    portfolio_value = float(summary["portfolio_value"])
    gain_loss = float(summary["total_gain_loss"])
    return_pct = float(summary["total_return_pct"])
    num_stocks = int(summary["num_stocks"])
    total_shares = float(summary["total_shares"])
    top_holding = summary["top_holding"] or "—"

    pl_class = "kpi-positive" if gain_loss >= 0 else "kpi-negative"
    pl_arrow = "▲" if gain_loss >= 0 else "▼"

    col1, col2, col3, col4 = st.columns(4, gap="medium")

    with col1:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Total Investment</div>
                <div class="kpi-value">${total_investment:,.2f}</div>
                <div class="kpi-sub">Total cost basis across holdings</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Portfolio Value</div>
                <div class="kpi-value">${portfolio_value:,.2f}</div>
                <div class="kpi-sub">Top holding: <strong>{top_holding}</strong></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Total Stocks</div>
                <div class="kpi-value">{num_stocks}</div>
                <div class="kpi-sub">{total_shares:,.4g} total shares held</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col4:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Net Gain / Loss</div>
                <div class="kpi-value {pl_class}">${gain_loss:+,.2f}</div>
                <div class="kpi-sub {pl_class}">{pl_arrow} {return_pct:+.2f}% overall return</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_charts(df: pd.DataFrame) -> None:
    """Render interactive Plotly charts for allocation, value comparison, and P/L."""
    chart_col1, chart_col2 = st.columns(2, gap="medium")

    with chart_col1:
        fig_alloc = px.pie(
            df,
            names="Symbol",
            values="Current Value ($)",
            hole=0.52,
            title="Portfolio Allocation by Market Value",
            color_discrete_sequence=px.colors.qualitative.Bold,
            hover_data=["Stock Name"],
        )
        fig_alloc.update_traces(
            textposition="inside",
            textinfo="label+percent",
        )
        fig_alloc.update_layout(
            margin=dict(t=50, b=20, l=20, r=20),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            legend_title_text="Ticker",
            height=380,
        )
        st.plotly_chart(fig_alloc, use_container_width=True)

    with chart_col2:
        fig_compare = go.Figure(
            data=[
                go.Bar(
                    name="Total Investment",
                    x=df["Symbol"],
                    y=df["Investment ($)"],
                    marker_color="#94A3B8",
                    hovertemplate="<b>%{x}</b><br>Invested: $%{y:,.2f}<extra></extra>",
                ),
                go.Bar(
                    name="Current Value",
                    x=df["Symbol"],
                    y=df["Current Value ($)"],
                    marker_color="#2563EB",
                    hovertemplate="<b>%{x}</b><br>Current Value: $%{y:,.2f}<extra></extra>",
                ),
            ]
        )
        fig_compare.update_layout(
            title="Investment Cost vs. Current Value",
            barmode="group",
            xaxis_title="Stock Symbol",
            yaxis_title="Amount (USD)",
            margin=dict(t=50, b=20, l=20, r=20),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            height=380,
        )
        fig_compare.update_yaxes(gridcolor="#E2E8F0", tickprefix="$")
        st.plotly_chart(fig_compare, use_container_width=True)

    # Horizontal bar chart for individual stock Profit / Loss
    sorted_df = df.sort_values(by="Gain / Loss ($)", ascending=True)
    bar_colors = ["#10B981" if val >= 0 else "#EF4444" for val in sorted_df["Gain / Loss ($)"]]

    fig_pl = go.Figure(
        go.Bar(
            x=sorted_df["Gain / Loss ($)"],
            y=sorted_df["Symbol"],
            orientation="h",
            marker_color=bar_colors,
            text=[f"${v:+,.2f} ({r:+.2f}%)" for v, r in zip(sorted_df["Gain / Loss ($)"], sorted_df["Return (%)"])],
            textposition="outside",
            hovertemplate="<b>%{y}</b><br>Gain/Loss: $%{x:+,.2f}<extra></extra>",
        )
    )
    fig_pl.update_layout(
        title="Unrealized Gain / Loss by Stock",
        xaxis_title="Profit / Loss (USD)",
        yaxis_title="",
        margin=dict(t=50, b=30, l=20, r=60),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=max(260, 58 * len(sorted_df) + 100),
    )
    fig_pl.update_xaxes(gridcolor="#E2E8F0", zeroline=True, zerolinecolor="#64748B", tickprefix="$")
    st.plotly_chart(fig_pl, use_container_width=True)


def render_dashboard_page() -> None:
    """Render the main portfolio overview dashboard."""
    portfolio = get_portfolio()
    summary = portfolio.get_summary()
    df = portfolio.to_dataframe()

    st.markdown(
        """
        <div class="hero-banner">
            <h1>Stock Portfolio Tracker</h1>
            <p>Monitor individual stock investments, track real-time valuations, visualize allocation, and export reports.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_kpi_cards(summary)
    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

    if df.empty:
        st.info(
            "Your portfolio is currently empty. Go to **Add Stock** in the sidebar to add holdings, "
            "or click **Load Sample Portfolio** in the sidebar to explore demo data."
        )
        return

    st.subheader("Portfolio Analytics")
    render_charts(df)

    st.subheader("Individual Stock Holdings")
    filter_col1, filter_col2 = st.columns([2, 1])
    with filter_col1:
        search_query = st.text_input(
            "Filter holdings by symbol or company name",
            placeholder="e.g. AAPL, Tesla...",
        ).strip().lower()
    with filter_col2:
        sort_by = st.selectbox(
            "Sort by",
            options=[
                "Current Value ($)",
                "Investment ($)",
                "Gain / Loss ($)",
                "Return (%)",
                "Symbol",
            ],
            index=0,
        )

    display_df = df.copy()
    if search_query:
        mask = (
            display_df["Symbol"].str.lower().str.contains(search_query, na=False)
            | display_df["Stock Name"].str.lower().str.contains(search_query, na=False)
        )
        display_df = display_df[mask]

    ascending = sort_by == "Symbol"
    display_df = display_df.sort_values(by=sort_by, ascending=ascending).reset_index(drop=True)

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Quantity": st.column_config.NumberColumn(format="%.2f"),
            "Buy Price ($)": st.column_config.NumberColumn(format="$%.2f"),
            "Current Price ($)": st.column_config.NumberColumn(format="$%.2f"),
            "Investment ($)": st.column_config.NumberColumn(format="$%.2f"),
            "Current Value ($)": st.column_config.NumberColumn(format="$%.2f"),
            "Gain / Loss ($)": st.column_config.NumberColumn(format="$%.2f"),
            "Return (%)": st.column_config.NumberColumn(format="%.2f%%"),
            "Allocation (%)": st.column_config.ProgressColumn(
                format="%.1f%%",
                min_value=0,
                max_value=100,
            ),
        },
    )


def _sync_predefined_inputs() -> None:
    """Populate add-stock inputs when the user picks a predefined ticker."""
    selected = st.session_state.get("predefined_picker", "AAPL")
    st.session_state["add_symbol_pre"] = selected
    st.session_state["add_name_pre"] = get_predefined_name(selected) or selected
    price = get_predefined_price(selected) or 100.0
    st.session_state["add_buy_price_pre"] = price
    st.session_state["add_curr_price_pre"] = price


def render_add_stock_page() -> None:
    """Render the form for adding predefined or custom stocks."""
    st.title("Add Stock to Portfolio")
    st.caption(
        "Choose a stock from the predefined market price dictionary or enter a custom stock symbol and price."
    )

    portfolio = get_portfolio()
    left_col, right_col = st.columns([3, 2], gap="large")

    with left_col:
        entry_mode = st.radio(
            "Entry Mode",
            options=["Predefined Stock", "Custom Stock"],
            horizontal=True,
        )

        if entry_mode == "Predefined Stock":
            predefined_symbols = list(PREDEFINED_STOCK_PRICES.keys())
            if "predefined_picker" not in st.session_state:
                st.session_state["predefined_picker"] = predefined_symbols[0]
                _sync_predefined_inputs()

            selected_symbol = st.selectbox(
                "Choose Predefined Stock Symbol",
                options=predefined_symbols,
                key="predefined_picker",
                format_func=lambda s: f"{s} — {PREDEFINED_STOCK_NAMES.get(s, s)} (${PREDEFINED_STOCK_PRICES[s]:,.2f})",
                on_change=_sync_predefined_inputs,
            )

            with st.form("add_predefined_form", clear_on_submit=False):
                c1, c2 = st.columns(2)
                with c1:
                    st.text_input(
                        "Stock Symbol",
                        key="add_symbol_pre",
                        disabled=True,
                    )
                    quantity_input = st.number_input(
                        "Quantity (Shares)",
                        min_value=0.0,
                        value=5.0,
                        step=1.0,
                        format="%.2f",
                        help="Enter the number of shares purchased.",
                    )
                with c2:
                    name_input = st.text_input(
                        "Stock Name",
                        key="add_name_pre",
                    )
                    buy_price_input = st.number_input(
                        "Buy / Entry Price ($)",
                        min_value=0.0,
                        step=0.50,
                        format="%.2f",
                        key="add_buy_price_pre",
                        help="Defaults to the predefined stock price, or enter your actual purchase price.",
                    )

                current_price_input = st.number_input(
                    "Current Market Price ($)",
                    min_value=0.0,
                    step=0.50,
                    format="%.2f",
                    key="add_curr_price_pre",
                    help="Auto-filled from the predefined price dictionary.",
                )
                merge_existing = st.checkbox(
                    "Merge if stock already exists in portfolio (averages buy price)",
                    value=True,
                )

                submitted = st.form_submit_button("Add Stock to Portfolio", type="primary", use_container_width=True)
                if submitted:
                    try:
                        holding = portfolio.add_stock(
                            symbol=selected_symbol,
                            name=name_input,
                            quantity=quantity_input,
                            buy_price=buy_price_input,
                            current_price=current_price_input,
                            merge_existing=merge_existing,
                        )
                        st.success(
                            f"Saved **{holding.symbol}** ({holding.name}): "
                            f"{holding.quantity:,.4g} shares | Investment: **${holding.investment_value:,.2f}** | "
                            f"Current Value: **${holding.current_value:,.2f}**."
                        )
                    except ValidationError as exc:
                        st.error(str(exc))

        else:
            with st.form("add_custom_form", clear_on_submit=True):
                c1, c2 = st.columns(2)
                with c1:
                    custom_symbol = st.text_input(
                        "Stock Symbol *",
                        placeholder="e.g. NVDA, IBM, BRK.B",
                        max_chars=10,
                    )
                    custom_quantity = st.text_input(
                        "Quantity (Shares) *",
                        placeholder="e.g. 10",
                    )
                with c2:
                    custom_name = st.text_input(
                        "Stock Name *",
                        placeholder="e.g. NVIDIA Corporation",
                        max_chars=80,
                    )
                    custom_buy_price = st.text_input(
                        "Stock / Buy Price ($) *",
                        placeholder="e.g. 145.50",
                    )

                custom_current_price = st.text_input(
                    "Current Market Price ($) (optional)",
                    placeholder="Leave blank to match Buy Price",
                )
                merge_custom = st.checkbox(
                    "Merge if stock already exists in portfolio",
                    value=False,
                )

                submitted_custom = st.form_submit_button(
                    "Add Custom Stock", type="primary", use_container_width=True
                )
                if submitted_custom:
                    try:
                        holding = portfolio.add_stock(
                            symbol=custom_symbol,
                            name=custom_name,
                            quantity=custom_quantity,
                            buy_price=custom_buy_price,
                            current_price=custom_current_price or None,
                            merge_existing=merge_custom,
                        )
                        st.success(
                            f"Added **{holding.symbol}** ({holding.name}): "
                            f"{holding.quantity:,.4g} shares at ${holding.buy_price:,.2f}."
                        )
                    except ValidationError as exc:
                        st.error(str(exc))

    with right_col:
        st.markdown("#### Predefined Stock Prices")
        st.caption("Stored in Python dictionary `PREDEFINED_STOCK_PRICES`:")
        catalog_df = pd.DataFrame(get_predefined_stocks_catalog())
        st.dataframe(
            catalog_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Predefined Price ($)": st.column_config.NumberColumn(format="$%.2f"),
            },
        )


def _load_edit_fields(symbol: str) -> None:
    """Populate edit form session state fields for the selected holding."""
    holding = get_portfolio().get_holding(symbol)
    if holding is None:
        return
    st.session_state["edit_loaded_symbol"] = holding.symbol
    st.session_state["edit_symbol"] = holding.symbol
    st.session_state["edit_name"] = holding.name
    st.session_state["edit_quantity"] = str(holding.quantity)
    st.session_state["edit_buy_price"] = f"{holding.buy_price:.2f}"
    st.session_state["edit_current_price"] = f"{holding.current_price:.2f}"


def render_manage_holdings_page() -> None:
    """Render edit and delete controls for existing portfolio holdings."""
    st.title("Manage Holdings")
    st.caption("Edit quantities, prices, company names, or remove stocks from your portfolio.")

    flash = st.session_state.pop("manage_flash", None)
    if flash:
        level, message = flash
        if level == "success":
            st.success(message)
        elif level == "info":
            st.info(message)

    portfolio = get_portfolio()
    if portfolio.is_empty():
        st.info("No holdings to manage yet. Add a stock from the **Add Stock** page first.")
        return

    symbols = [h.symbol for h in portfolio.holdings]
    pending_symbol = st.session_state.pop("pending_manage_symbol", None)
    if pending_symbol in symbols:
        st.session_state["manage_selected_symbol"] = pending_symbol
    elif st.session_state.get("manage_selected_symbol") not in symbols:
        st.session_state["manage_selected_symbol"] = symbols[0]

    selected_symbol = st.selectbox(
        "Select a Stock to Edit or Delete",
        options=symbols,
        key="manage_selected_symbol",
    )

    if st.session_state.get("edit_loaded_symbol") != selected_symbol:
        _load_edit_fields(selected_symbol)

    action_col1, action_col2 = st.columns([2, 3], gap="large")

    with action_col1:
        st.markdown("#### Current Position Snapshot")
        holding = portfolio.get_holding(selected_symbol)
        if holding:
            st.metric("Investment Cost", f"${holding.investment_value:,.2f}")
            st.metric(
                "Current Value",
                f"${holding.current_value:,.2f}",
                delta=f"${holding.gain_loss:+,.2f} ({holding.return_pct:+.2f}%)",
            )

        st.divider()
        if st.button("Sync Predefined Market Prices", use_container_width=True):
            updated_syms = portfolio.sync_predefined_prices()
            if updated_syms:
                st.session_state.pop("edit_loaded_symbol", None)
                st.session_state["manage_flash"] = (
                    "success",
                    f"Synced market prices for: {', '.join(updated_syms)}",
                )
                st.rerun()
            else:
                st.info("None of your current holdings are in the predefined stock dictionary.")

        st.markdown("#### Delete Holding")
        confirm_delete = st.checkbox(
            f"Confirm removal of {selected_symbol}",
            key=f"confirm_del_{selected_symbol}",
        )
        if st.button(
            f"Delete {selected_symbol}",
            type="secondary",
            use_container_width=True,
            disabled=not confirm_delete,
        ):
            try:
                removed = portfolio.delete_stock(selected_symbol)
                st.session_state.pop("edit_loaded_symbol", None)
                st.session_state["manage_flash"] = (
                    "success",
                    f"Removed **{removed.symbol}** ({removed.name}) from portfolio.",
                )
                st.rerun()
            except ValidationError as exc:
                st.error(str(exc))

    with action_col2:
        st.markdown("#### Edit Stock Details")
        with st.form("edit_holding_form"):
            e_col1, e_col2 = st.columns(2)
            with e_col1:
                new_symbol = st.text_input("Stock Symbol", key="edit_symbol", max_chars=10)
                new_qty = st.text_input("Quantity (Shares)", key="edit_quantity")
                new_curr_price = st.text_input("Current Price ($)", key="edit_current_price")
            with e_col2:
                new_name = st.text_input("Stock Name", key="edit_name", max_chars=80)
                new_buy_price = st.text_input("Buy Price ($)", key="edit_buy_price")

            save_changes = st.form_submit_button("Save Changes", type="primary", use_container_width=True)
            if save_changes:
                try:
                    updated = portfolio.update_stock(
                        original_symbol=selected_symbol,
                        symbol=new_symbol,
                        name=new_name,
                        quantity=new_qty,
                        buy_price=new_buy_price,
                        current_price=new_curr_price,
                    )
                    st.session_state["pending_manage_symbol"] = updated.symbol
                    st.session_state.pop("edit_loaded_symbol", None)
                    st.session_state["manage_flash"] = (
                        "success",
                        f"Updated **{updated.symbol}** ({updated.name}) successfully.",
                    )
                    st.rerun()
                except ValidationError as exc:
                    st.error(str(exc))


def render_export_page() -> None:
    """Render CSV and TXT export previews and download buttons."""
    st.title("Export Portfolio Reports")
    st.caption("Download your current portfolio holdings and summary as a CSV spreadsheet or formatted TXT report.")

    portfolio = get_portfolio()
    df = portfolio.to_dataframe()
    summary = portfolio.get_summary()

    if df.empty:
        st.warning("Your portfolio is empty. Add at least one stock before exporting reports.")
        return

    timestamp_slug = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_bytes = export_to_csv(df)
    txt_report = export_to_txt(df, summary)

    exp_col1, exp_col2 = st.columns(2, gap="large")

    with exp_col1:
        st.subheader("CSV Export")
        st.write("Ideal for Excel, Google Sheets, and further data analysis.")
        st.download_button(
            label="Download Portfolio CSV (.csv)",
            data=csv_bytes,
            file_name=f"stock_portfolio_{timestamp_slug}.csv",
            mime="text/csv",
            type="primary",
            use_container_width=True,
        )
        st.dataframe(df, use_container_width=True, hide_index=True)

    with exp_col2:
        st.subheader("TXT Report Export")
        st.write("Clean, human-readable portfolio statement ready for submission or printing.")
        st.download_button(
            label="Download Portfolio Report (.txt)",
            data=txt_report.encode("utf-8"),
            file_name=f"stock_portfolio_report_{timestamp_slug}.txt",
            mime="text/plain",
            type="primary",
            use_container_width=True,
        )
        st.code(txt_report, language="text")


def render_market_guide_page() -> None:
    """Render the predefined price dictionary reference and project guide."""
    st.title("Market Prices & Project Guide")
    st.caption("Predefined stock reference prices and quick guide for the CodeAlpha Stock Portfolio Tracker.")

    st.subheader("Predefined Stock Price Dictionary")
    catalog_df = pd.DataFrame(get_predefined_stocks_catalog())
    st.dataframe(
        catalog_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Predefined Price ($)": st.column_config.NumberColumn(format="$%.2f"),
        },
    )

    with st.expander("View Python Dictionary Definition (`PREDEFINED_STOCK_PRICES`)"):
        st.code(
            "PREDEFINED_STOCK_PRICES = " + repr(PREDEFINED_STOCK_PRICES),
            language="python",
        )

    st.subheader("How to Use This Application")
    st.markdown(
        """
        1. **Dashboard**: Inspect your summary KPI cards (`Total Investment`, `Portfolio Value`, `Total Stocks`, `Net Gain / Loss`) and interactive charts.
        2. **Add Stock**: Select from predefined stocks (`AAPL`, `TSLA`, `GOOG`, `MSFT`, `AMZN`, etc.) or add any custom stock with full input validation.
        3. **Manage Holdings**: Update quantities, adjust buy or current prices, sync market prices from the predefined dictionary, or delete positions.
        4. **Export & Reports**: Preview and download your complete portfolio in `.csv` or `.txt` format.
        """
    )


def render_sidebar() -> str:
    """Render sidebar navigation, quick portfolio stats, and sample data controls."""
    with st.sidebar:
        st.markdown(
            """
            <div class="sidebar-brand">
                <h2>📈 Portfolio Tracker</h2>
                <span>CodeAlpha Python Internship</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        page = st.radio(
            "Navigation",
            options=[
                "Dashboard",
                "Add Stock",
                "Manage Holdings",
                "Export & Reports",
                "Market Prices & Guide",
            ],
            key="nav_page",
        )

        portfolio = get_portfolio()
        summary = portfolio.get_summary()

        st.divider()
        st.markdown("**Quick Snapshot**")
        st.metric("Portfolio Value", f"${summary['portfolio_value']:,.2f}")
        st.metric("Holdings Count", f"{summary['num_stocks']} stocks")

        st.divider()
        st.markdown("**Data Controls**")
        if st.button("Load Sample Portfolio", use_container_width=True):
            try:
                st.session_state.portfolio = PortfolioManager.load_from_json(SAMPLE_DATA_PATH)
                st.session_state.pop("edit_loaded_symbol", None)
                st.success("Sample portfolio loaded.")
                st.rerun()
            except (ValidationError, OSError) as exc:
                st.error(f"Could not load sample data: {exc}")

        if st.button("Clear All Stocks", use_container_width=True):
            portfolio.clear()
            st.session_state.pop("edit_loaded_symbol", None)
            st.info("Portfolio cleared.")
            st.rerun()

    return page


def main() -> None:
    """Application entrypoint."""
    inject_custom_css()
    init_session_state()
    selected_page = render_sidebar()

    if selected_page == "Dashboard":
        render_dashboard_page()
    elif selected_page == "Add Stock":
        render_add_stock_page()
    elif selected_page == "Manage Holdings":
        render_manage_holdings_page()
    elif selected_page == "Export & Reports":
        render_export_page()
    elif selected_page == "Market Prices & Guide":
        render_market_guide_page()


if __name__ == "__main__":
    main()
