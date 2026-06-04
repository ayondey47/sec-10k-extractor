"""Export metrics and ratios to CSV or Excel."""
import csv
import io
from dataclasses import asdict
from typing import Optional

from .extractor import AnnualMetrics
from .ratios import FinancialRatios


def _fmt(val: Optional[float], is_ratio: bool = False) -> str:
    if val is None:
        return "N/A"
    if is_ratio:
        return f"{val:.2%}"
    if abs(val) >= 1_000_000_000:
        return f"${val / 1_000_000_000:.2f}B"
    if abs(val) >= 1_000_000:
        return f"${val / 1_000_000:.2f}M"
    return f"{val:,.0f}"


def metrics_to_csv(metrics_list: list[AnnualMetrics]) -> bytes:
    buf = io.StringIO()
    fields = list(asdict(metrics_list[0]).keys()) if metrics_list else []
    writer = csv.DictWriter(buf, fieldnames=fields)
    writer.writeheader()
    for m in metrics_list:
        writer.writerow(asdict(m))
    return buf.getvalue().encode()


def export_excel(
    company_name: str,
    metrics_list: list[AnnualMetrics],
    ratios_list: list[FinancialRatios],
) -> Optional[bytes]:
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment, numbers
        from openpyxl.utils import get_column_letter
    except ImportError:
        return None

    wb = openpyxl.Workbook()

    HEADER_FILL = PatternFill("solid", fgColor="1F3864")
    HEADER_FONT = Font(bold=True, color="FFFFFF")
    ALT_FILL = PatternFill("solid", fgColor="DCE6F1")
    TITLE_FONT = Font(bold=True, size=14, color="1F3864")

    def _write_sheet(ws, title: str, headers: list[str], rows: list[list]):
        ws.title = title
        ws.append([title])
        ws["A1"].font = TITLE_FONT
        ws.append([])
        ws.append(headers)
        for cell in ws[3]:
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT
            cell.alignment = Alignment(horizontal="center")
        for i, row in enumerate(rows):
            ws.append(row)
            if i % 2 == 0:
                for cell in ws[ws.max_row]:
                    cell.fill = ALT_FILL
        for col in ws.columns:
            max_len = max(len(str(c.value or "")) for c in col)
            ws.column_dimensions[get_column_letter(col[0].column)].width = min(max_len + 3, 25)

    # ── Metrics sheet ──────────────────────────────────────────────
    ws_m = wb.active
    metric_headers = [
        "Year", "Revenue", "Gross Profit", "Op. Income", "Net Income",
        "EPS (Basic)", "EPS (Diluted)", "Total Assets", "Total Liabilities",
        "Equity", "LT Debt", "Op. Cash Flow", "CapEx", "R&D",
    ]
    metric_rows = []
    for m in metrics_list:
        metric_rows.append([
            m.fiscal_year,
            _fmt(m.revenue), _fmt(m.gross_profit), _fmt(m.operating_income),
            _fmt(m.net_income), _fmt(m.eps_basic, False), _fmt(m.eps_diluted, False),
            _fmt(m.total_assets), _fmt(m.total_liabilities), _fmt(m.stockholders_equity),
            _fmt(m.long_term_debt), _fmt(m.operating_cash_flow), _fmt(m.capex),
            _fmt(m.research_development),
        ])
    _write_sheet(ws_m, f"{company_name} — Income & Balance", metric_headers, metric_rows)

    # ── Ratios sheet ───────────────────────────────────────────────
    ws_r = wb.create_sheet()
    ratio_headers = [
        "Year", "Gross Margin", "Op. Margin", "Net Margin",
        "ROA", "ROE", "Debt/Equity", "Debt/Assets", "Free Cash Flow", "R&D Intensity",
    ]
    ratio_rows = []
    for r in ratios_list:
        ratio_rows.append([
            r.fiscal_year,
            _fmt(r.gross_margin, True), _fmt(r.operating_margin, True),
            _fmt(r.net_margin, True), _fmt(r.return_on_assets, True),
            _fmt(r.return_on_equity, True),
            _fmt(r.debt_to_equity, False) if r.debt_to_equity is None else f"{r.debt_to_equity:.2f}x",
            _fmt(r.debt_to_assets, True),
            _fmt(r.free_cash_flow), _fmt(r.rd_intensity, True),
        ])
    _write_sheet(ws_r, "Financial Ratios", ratio_headers, ratio_rows)

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
