import sys
import os
import streamlit as st
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

st.set_page_config(page_title="Ratios — SEC 10-K Extractor", page_icon="📐", layout="wide")
st.title("📐 Financial Ratios")

if "ratios_list" not in st.session_state:
    st.warning("No data loaded. Go to **1 Search** first.")
    st.stop()

ratios_list = st.session_state["ratios_list"]
name = st.session_state.get("company_name", "")
ticker = st.session_state.get("ticker", "")

st.subheader(f"{name} ({ticker})")

def _pct(val):
    return f"{val:.1%}" if val is not None else "N/A"

def _x(val):
    return f"{val:.2f}x" if val is not None else "N/A"

def _fmt(val):
    if val is None:
        return "N/A"
    if abs(val) >= 1e9:
        return f"${val/1e9:.2f}B"
    if abs(val) >= 1e6:
        return f"${val/1e6:.2f}M"
    return f"${val:,.0f}"

latest = ratios_list[-1]
kpi_cols = st.columns(5)
kpi_cols[0].metric("Gross Margin", _pct(latest.gross_margin))
kpi_cols[1].metric("Net Margin", _pct(latest.net_margin))
kpi_cols[2].metric("ROE", _pct(latest.return_on_equity))
kpi_cols[3].metric("ROA", _pct(latest.return_on_assets))
kpi_cols[4].metric("Debt/Equity", _x(latest.debt_to_equity))

st.markdown("---")

rows = []
for r in reversed(ratios_list):
    rows.append({
        "Year": r.fiscal_year,
        "Gross Margin": _pct(r.gross_margin),
        "Operating Margin": _pct(r.operating_margin),
        "Net Margin": _pct(r.net_margin),
        "ROA": _pct(r.return_on_assets),
        "ROE": _pct(r.return_on_equity),
        "Debt/Equity": _x(r.debt_to_equity),
        "Debt/Assets": _pct(r.debt_to_assets),
        "Free Cash Flow": _fmt(r.free_cash_flow),
        "R&D Intensity": _pct(r.rd_intensity),
    })

df = pd.DataFrame(rows)
st.dataframe(df, use_container_width=True, hide_index=True)

st.markdown("---")
st.subheader("Margin Trends")
margin_df = pd.DataFrame({
    "Year": [r.fiscal_year for r in ratios_list],
    "Gross Margin": [r.gross_margin for r in ratios_list],
    "Operating Margin": [r.operating_margin for r in ratios_list],
    "Net Margin": [r.net_margin for r in ratios_list],
}).set_index("Year").dropna(how="all")
if not margin_df.empty:
    st.line_chart(margin_df)
