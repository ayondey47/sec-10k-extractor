import sys
import os
import streamlit as st
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

st.set_page_config(page_title="Metrics — SEC 10-K Extractor", page_icon="📈", layout="wide")
st.title("📈 Financial Metrics")

if "metrics_list" not in st.session_state:
    st.warning("No data loaded. Go to **1 Search** first.")
    st.stop()

metrics_list = st.session_state["metrics_list"]
name = st.session_state.get("company_name", "")
ticker = st.session_state.get("ticker", "")

st.subheader(f"{name} ({ticker})")

def _fmt_dollars(val, decimals=2):
    if val is None:
        return "N/A"
    if abs(val) >= 1e12:
        return f"${val/1e12:.{decimals}f}T"
    if abs(val) >= 1e9:
        return f"${val/1e9:.{decimals}f}B"
    if abs(val) >= 1e6:
        return f"${val/1e6:.{decimals}f}M"
    return f"${val:,.0f}"

# Most recent year KPIs
latest = metrics_list[-1]
prev = metrics_list[-2] if len(metrics_list) > 1 else None

kpi_cols = st.columns(5)
kpis = [
    ("Revenue", latest.revenue, prev.revenue if prev else None),
    ("Net Income", latest.net_income, prev.net_income if prev else None),
    ("EPS (Diluted)", latest.eps_diluted, prev.eps_diluted if prev else None),
    ("Total Assets", latest.total_assets, prev.total_assets if prev else None),
    ("Op. Cash Flow", latest.operating_cash_flow, prev.operating_cash_flow if prev else None),
]

for col, (label, val, prev_val) in zip(kpi_cols, kpis):
    display = _fmt_dollars(val) if label != "EPS (Diluted)" else (f"${val:.2f}" if val else "N/A")
    if prev_val is not None and val is not None and prev_val != 0:
        delta_pct = (val - prev_val) / abs(prev_val) * 100
        col.metric(label, display, f"{delta_pct:+.1f}% YoY")
    else:
        col.metric(label, display)

st.markdown("---")

# Full table
rows = []
for m in reversed(metrics_list):
    rows.append({
        "Year": m.fiscal_year,
        "Revenue": _fmt_dollars(m.revenue),
        "Gross Profit": _fmt_dollars(m.gross_profit),
        "Operating Income": _fmt_dollars(m.operating_income),
        "Net Income": _fmt_dollars(m.net_income),
        "EPS Basic": f"${m.eps_basic:.2f}" if m.eps_basic else "N/A",
        "EPS Diluted": f"${m.eps_diluted:.2f}" if m.eps_diluted else "N/A",
        "Total Assets": _fmt_dollars(m.total_assets),
        "Total Liabilities": _fmt_dollars(m.total_liabilities),
        "Stockholders Equity": _fmt_dollars(m.stockholders_equity),
        "LT Debt": _fmt_dollars(m.long_term_debt),
        "Op. Cash Flow": _fmt_dollars(m.operating_cash_flow),
        "CapEx": _fmt_dollars(m.capex),
        "R&D": _fmt_dollars(m.research_development),
    })

df = pd.DataFrame(rows)
st.dataframe(df, use_container_width=True, hide_index=True)

st.markdown("---")
st.subheader("Revenue & Net Income Trend")
chart_data = pd.DataFrame({
    "Year": [m.fiscal_year for m in metrics_list],
    "Revenue ($B)": [m.revenue / 1e9 if m.revenue else None for m in metrics_list],
    "Net Income ($B)": [m.net_income / 1e9 if m.net_income else None for m in metrics_list],
}).set_index("Year").dropna(how="all")
if not chart_data.empty:
    st.line_chart(chart_data)
