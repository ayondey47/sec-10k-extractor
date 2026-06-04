import json
import time
import urllib.request
import urllib.error
from typing import Optional

HEADERS = {"User-Agent": "sec-10k-extractor ayondey07@gmail.com"}
BASE = "https://data.sec.gov"
TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"

_ticker_cache: dict[str, str] = {}


def _get(url: str) -> dict:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode())


def load_ticker_map() -> dict[str, str]:
    """Return {TICKER_UPPER: zero-padded CIK} from SEC master list."""
    global _ticker_cache
    if _ticker_cache:
        return _ticker_cache
    data = _get(TICKERS_URL)
    _ticker_cache = {
        v["ticker"].upper(): str(v["cik_str"]).zfill(10)
        for v in data.values()
    }
    return _ticker_cache


def get_cik(ticker: str) -> str:
    """Resolve ticker symbol to zero-padded 10-digit CIK."""
    tmap = load_ticker_map()
    cik = tmap.get(ticker.upper())
    if not cik:
        raise ValueError(f"Ticker '{ticker}' not found in SEC EDGAR.")
    return cik


def get_company_facts(cik: str) -> dict:
    """Fetch full XBRL company facts from EDGAR."""
    url = f"{BASE}/api/xbrl/companyfacts/CIK{cik}.json"
    return _get(url)


def get_submissions(cik: str) -> dict:
    """Fetch submission metadata (company name, SIC, filings list)."""
    url = f"{BASE}/submissions/CIK{cik}.json"
    return _get(url)


def company_name(cik: str) -> str:
    try:
        subs = get_submissions(cik)
        return subs.get("name", "Unknown")
    except Exception:
        return "Unknown"
