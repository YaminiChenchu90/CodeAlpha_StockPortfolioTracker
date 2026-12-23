# Stock Portfolio Tracker 📈

A modern, full-stack **Stock Portfolio Tracker** web application built with **Python**, **Streamlit**, **Pandas**, and **Plotly** for the **CodeAlpha Python Programming Internship**.

---

## Key Features

- **Modern Dashboard UI**: Clean FinTech-inspired layout with sidebar navigation, responsive KPI summary cards (*Total Investment*, *Portfolio Value*, *Total Stocks*, and *Net Gain / Loss*), and searchable/sortable holdings tables.
- **Predefined Stock Dictionary**: Built-in Python dictionary (`PREDEFINED_STOCK_PRICES`) storing reference market prices for popular tickers (`AAPL`, `TSLA`, `GOOG`, `MSFT`, `AMZN`, `NVDA`, `META`, `NFLX`) with auto-fill support.
- **Custom & Predefined Stock Entry**: Add predefined stocks with one click or enter custom stock symbols, company names, quantities, buy prices, and current market prices.
- **Automatic Portfolio Calculations**: Automatically computes individual stock investment cost, current market value, unrealized profit/loss, percentage return, portfolio allocation %, and overall portfolio totals.
- **Full CRUD Management**: Add new positions (with optional weighted-average merging), edit existing holdings, sync market prices from the predefined dictionary, or delete positions safely with confirmation.
- **Interactive Charts (Plotly)**:
  - Portfolio Allocation Donut Chart
  - Investment Cost vs. Current Value Grouped Bar Chart
  - Unrealized Gain / Loss Horizontal Bar Chart
- **Export Reports (CSV & TXT)**: Preview and download portfolio holdings as a `.csv` spreadsheet or a formatted `.txt` summary report.
- **Strict Input Validation & Error Handling**: Validates ticker formats, stock names, positive finite quantities/prices, duplicate symbols, and malformed JSON data with clear user-friendly error messages.

---

## Project Structure

```text
stock-portfolio-tracker/
├── .streamlit/
│   └── config.toml             # Streamlit theme and server configuration
├── data/
│   └── sample_portfolio.json   # Sample portfolio holdings for instant demo
├── src/
│   ├── __init__.py
│   ├── stock_data.py           # Predefined stock prices Python dictionary & company names
│   ├── validators.py           # Input validation and custom ValidationError handling
│   ├── portfolio.py            # PortfolioManager, calculations, CRUD, and Pandas DataFrame builder
│   └── exporters.py            # CSV and formatted TXT report generators
├── tests/
│   ├── test_app.py             # Streamlit AppTest UI integration tests
│   ├── test_exporters.py       # Export unit tests
│   ├── test_portfolio.py       # Portfolio calculation and CRUD tests
│   └── test_validators.py      # Input validation tests
├── app.py                      # Main Streamlit web application
├── requirements.txt            # Python dependencies
└── README.md                   # Project documentation
```

---

## Installation & Execution Instructions

### 1. Navigate to the project directory
```bash
cd stock-portfolio-tracker
```

### 2. (Optional) Create and activate a virtual environment
**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install required packages
```bash
pip install -r requirements.txt
```

### 4. Run the Streamlit web application
```bash
streamlit run app.py
```
The dashboard will open automatically in your browser at `http://localhost:8501`.

### 5. Run automated tests
```bash
pytest -v
```

---

## Sample Data

The project ships with [`data/sample_portfolio.json`](data/sample_portfolio.json) containing five sample holdings (`AAPL`, `TSLA`, `GOOG`, `MSFT`, `AMZN`) so the dashboard displays realistic metrics and charts immediately on startup. Use the sidebar buttons (**Load Sample Portfolio** / **Clear All Stocks**) at any time to reset or start from scratch.
