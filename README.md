# SEC 10-K Financial Metrics Extractor

A multi-page Streamlit app that pulls annual financial metrics directly from **SEC EDGAR's free XBRL API** — no API key, no scraping, structured data only.

Enter any US public company ticker and get 5+ years of income statement, balance sheet, and cash flow metrics with computed financial ratios and Excel/CSV export.

## Features

- **Ticker lookup** — resolves any US ticker to SEC CIK via EDGAR master list
- **XBRL data extraction** — parses structured XBRL company facts (no HTML scraping)
- **14 financial metrics** per year: revenue, gross profit, operating income, net income, EPS (basic & diluted), total assets/liabilities, stockholders' equity, LT debt, operating cash flow, CapEx, R&D
- **9 financial ratios**: gross/operating/net margin, ROA, ROE, debt-to-equity, debt-to-assets, free cash flow, R&D intensity
- **YoY delta** displayed on KPI cards
- **Export** — color-coded Excel workbook (2 sheets) or raw CSV

## Tech Stack

- Python 3.10+
- Streamlit (multi-page app)
- SEC EDGAR XBRL Company Facts API (free, no auth)
- openpyxl for Excel export

## Setup

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Usage

1. Go to **1 Search**, enter a ticker (e.g., `AAPL`, `MSFT`, `JNJ`)
2. Select number of years (1–10)
3. Click **Fetch 10-K Data**
4. Navigate to **Metrics**, **Ratios**, or **Export**

## Data Source

All data comes from SEC EDGAR's XBRL API:
- `https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json`
- `https://www.sec.gov/files/company_tickers.json`

Only companies with XBRL-tagged filings are supported (required since 2009 for large accelerated filers).

## Tests

```bash
pytest tests/ -v
```

36 tests covering metric extraction (14 metrics × 3 years), ratio computation (9 ratios), edge cases (missing data, zero denominators, quarterly exclusion).
