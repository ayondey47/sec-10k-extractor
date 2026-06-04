"""
Extract annual financial metrics from SEC EDGAR XBRL company facts JSON.

Each metric maps to an ordered list of XBRL concept names to try (fallback chain).
Annual values are taken from DEI or us-gaap facts with form="10-K" or form="10-K405".
"""
from dataclasses import dataclass, field
from typing import Optional

METRIC_CONCEPTS: dict[str, list[str]] = {
    "revenue": [
        "RevenueFromContractWithCustomerExcludingAssessedTax",
        "RevenueFromContractWithCustomerIncludingAssessedTax",
        "Revenues",
        "SalesRevenueNet",
        "SalesRevenueGoodsNet",
        "RevenuesNetOfInterestExpense",
    ],
    "gross_profit": ["GrossProfit"],
    "operating_income": ["OperatingIncomeLoss"],
    "net_income": ["NetIncomeLoss", "NetIncome", "ProfitLoss"],
    "eps_basic": ["EarningsPerShareBasic"],
    "eps_diluted": ["EarningsPerShareDiluted"],
    "total_assets": ["Assets"],
    "total_liabilities": ["Liabilities"],
    "stockholders_equity": [
        "StockholdersEquity",
        "StockholdersEquityAttributableToParent",
        "EquityAttributableToParentsOfSubsidiary",
    ],
    "long_term_debt": ["LongTermDebt", "LongTermDebtNoncurrent"],
    "operating_cash_flow": ["NetCashProvidedByUsedInOperatingActivities"],
    "capex": ["PaymentsToAcquirePropertyPlantAndEquipment"],
    "research_development": ["ResearchAndDevelopmentExpense"],
    "shares_outstanding": [
        "CommonStockSharesOutstanding",
        "CommonStockSharesIssued",
    ],
}

ANNUAL_FORMS = {"10-K", "10-K405", "10-KSB"}


@dataclass
class AnnualMetrics:
    fiscal_year: int
    revenue: Optional[float] = None
    gross_profit: Optional[float] = None
    operating_income: Optional[float] = None
    net_income: Optional[float] = None
    eps_basic: Optional[float] = None
    eps_diluted: Optional[float] = None
    total_assets: Optional[float] = None
    total_liabilities: Optional[float] = None
    stockholders_equity: Optional[float] = None
    long_term_debt: Optional[float] = None
    operating_cash_flow: Optional[float] = None
    capex: Optional[float] = None
    research_development: Optional[float] = None
    shares_outstanding: Optional[float] = None


def _annual_values_from_concept(units: dict) -> dict[int, float]:
    """
    Given the 'units' dict for one concept, return {fiscal_year: value}
    for 10-K annual filings. For flow statements (period start→end), pick
    entries where the duration is roughly one year (300–400 days).
    For instant (point-in-time), just use the year of 'end'.
    """
    result: dict[int, float] = {}
    for unit_vals in units.values():
        for entry in unit_vals:
            form = entry.get("form", "")
            if form not in ANNUAL_FORMS:
                continue
            end_year = int(entry["end"][:4])
            start = entry.get("start")
            if start:
                from datetime import date
                s = date.fromisoformat(start)
                e = date.fromisoformat(entry["end"])
                days = (e - s).days
                if not (300 <= days <= 400):
                    continue
            val = entry.get("val")
            if val is None:
                continue
            # Keep most recent filing for each fiscal year
            if end_year not in result:
                result[end_year] = float(val)
    return result


def extract_metrics(facts: dict, years: Optional[list[int]] = None) -> list[AnnualMetrics]:
    """
    Extract AnnualMetrics for each available 10-K year.

    facts: the full XBRL company facts JSON (already parsed to dict).
    years: if provided, only return metrics for those years.
    """
    gaap = facts.get("facts", {}).get("us-gaap", {})

    # Collect available data per metric
    metric_data: dict[str, dict[int, float]] = {}
    for metric, concepts in METRIC_CONCEPTS.items():
        for concept in concepts:
            if concept in gaap:
                data = _annual_values_from_concept(gaap[concept].get("units", {}))
                if data:
                    metric_data[metric] = data
                    break

    # Determine which years have at least revenue or net_income
    all_years: set[int] = set()
    for key in ("revenue", "net_income", "total_assets"):
        all_years.update(metric_data.get(key, {}).keys())

    if years:
        all_years = all_years & set(years)

    results = []
    for yr in sorted(all_years):
        m = AnnualMetrics(fiscal_year=yr)
        for attr in (
            "revenue", "gross_profit", "operating_income", "net_income",
            "eps_basic", "eps_diluted", "total_assets", "total_liabilities",
            "stockholders_equity", "long_term_debt", "operating_cash_flow",
            "capex", "research_development", "shares_outstanding",
        ):
            val = metric_data.get(attr, {}).get(yr)
            if val is not None:
                setattr(m, attr, val)
        results.append(m)

    return results
