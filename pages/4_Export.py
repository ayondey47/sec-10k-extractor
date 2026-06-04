import sys
import os
from datetime import datetime
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.exporter import export_excel, metrics_to_csv

st.set_page_config(page_title="Export — SEC 10-K Extractor", page_icon="📥", layout="wide")
st.title("📥 Export Data")

if "metrics_list" not in st.session_state:
    st.warning("No data loaded. Go to **1 Search** first.")
    st.stop()

metrics_list = st.session_state["metrics_list"]
ratios_list = st.session_state["ratios_list"]
name = st.session_state.get("company_name", "Company")
ticker = st.session_state.get("ticker", "ticker")
date_str = datetime.now().strftime("%Y%m%d")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Excel Workbook")
    st.markdown("Color-coded Excel report with two sheets: **Income & Balance** and **Financial Ratios**.")
    excel_bytes = export_excel(name, metrics_list, ratios_list)
    if excel_bytes:
        st.download_button(
            "📥 Download Excel Report",
            data=excel_bytes,
            file_name=f"{ticker}_10k_{date_str}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
    else:
        st.warning("openpyxl not installed. Run `pip install openpyxl`.")

with col2:
    st.subheader("CSV Export")
    st.markdown("Raw numeric metrics CSV for further analysis in Excel, Python, or R.")
    csv_bytes = metrics_to_csv(metrics_list)
    st.download_button(
        "📄 Download Metrics CSV",
        data=csv_bytes,
        file_name=f"{ticker}_metrics_{date_str}.csv",
        mime="text/csv",
        use_container_width=True,
    )

st.markdown("---")
st.subheader("Data Summary")
st.markdown(
    f"**Company:** {name} ({ticker})  |  "
    f"**Years:** {metrics_list[0].fiscal_year} – {metrics_list[-1].fiscal_year}  |  "
    f"**Records:** {len(metrics_list)} annual filings"
)
