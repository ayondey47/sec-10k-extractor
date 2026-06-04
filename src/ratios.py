"""Compute financial ratios from AnnualMetrics."""
from dataclasses import dataclass
from typing import Optional

from .extractor import AnnualMetrics


@dataclass
class FinancialRatios:
    fiscal_year: int
    gross_margin: Optional[float] = None       # gross_profit / revenue
    operating_margin: Optional[float] = None   # operating_income / revenue
    net_margin: Optional[float] = None         # net_income / revenue
    return_on_assets: Optional[float] = None   # net_income / total_assets
    return_on_equity: Optional[float] = None   # net_income / stockholders_equity
    debt_to_equity: Optional[float] = None     # total_liabilities / stockholders_equity
    debt_to_assets: Optional[float] = None     # total_liabilities / total_assets
    free_cash_flow: Optional[float] = None     # operating_cash_flow - capex
    rd_intensity: Optional[float] = None       # research_development / revenue


def _safe_div(numerator: Optional[float], denominator: Optional[float]) -> Optional[float]:
    if numerator is None or denominator is None or denominator == 0:
        return None
    return round(numerator / denominator, 4)


def compute_ratios(metrics: AnnualMetrics) -> FinancialRatios:
    r = FinancialRatios(fiscal_year=metrics.fiscal_year)
    r.gross_margin = _safe_div(metrics.gross_profit, metrics.revenue)
    r.operating_margin = _safe_div(metrics.operating_income, metrics.revenue)
    r.net_margin = _safe_div(metrics.net_income, metrics.revenue)
    r.return_on_assets = _safe_div(metrics.net_income, metrics.total_assets)
    r.return_on_equity = _safe_div(metrics.net_income, metrics.stockholders_equity)
    r.debt_to_equity = _safe_div(metrics.total_liabilities, metrics.stockholders_equity)
    r.debt_to_assets = _safe_div(metrics.total_liabilities, metrics.total_assets)
    if metrics.operating_cash_flow is not None and metrics.capex is not None:
        r.free_cash_flow = metrics.operating_cash_flow - abs(metrics.capex)
    elif metrics.operating_cash_flow is not None:
        r.free_cash_flow = metrics.operating_cash_flow
    r.rd_intensity = _safe_div(metrics.research_development, metrics.revenue)
    return r


def compute_ratios_series(metrics_list: list[AnnualMetrics]) -> list[FinancialRatios]:
    return [compute_ratios(m) for m in metrics_list]
