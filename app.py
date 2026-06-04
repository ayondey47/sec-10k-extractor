import streamlit as st

st.set_page_config(
    page_title="SEC 10-K Extractor",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("📊 SEC 10-K Financial Metrics Extractor")
st.markdown(
    "Enter a ticker symbol to pull annual financial metrics directly from SEC EDGAR "
    "using the free XBRL company facts API — no API key required."
)
st.page_link("pages/1_Search.py", label="Get started →", icon="🔍")
