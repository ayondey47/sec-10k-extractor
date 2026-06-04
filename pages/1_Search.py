import sys
import os
import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.edgar import get_cik, get_company_facts, company_name as fetch_company_name
from src.extractor import extract_metrics
from src.ratios import compute_ratios_series

st.set_page_config(page_title="Search — SEC 10-K Extractor", page_icon="🔍", layout="wide")
st.title("🔍 Company Search")

with st.form("search_form"):
    col1, col2, col3 = st.columns([3, 2, 1])
    with col1:
        ticker = st.text_input("Ticker Symbol", placeholder="e.g. AAPL, MSFT, JNJ").upper().strip()
    with col2:
        num_years = st.number_input("Years of history", min_value=1, max_value=10, value=5)
    with col3:
        st.write("")
        st.write("")
        submitted = st.form_submit_button("Fetch 10-K Data", use_container_width=True)

if submitted and ticker:
    with st.spinner(f"Fetching EDGAR data for {ticker}…"):
        try:
            cik = get_cik(ticker)
            facts = get_company_facts(cik)
            name = fetch_company_name(cik)
            metrics_list = extract_metrics(facts)
            # Limit to most recent N years
            metrics_list = metrics_list[-num_years:]
            ratios_list = compute_ratios_series(metrics_list)

            if not metrics_list:
                st.error(
                    f"No annual 10-K data found for {ticker}. "
                    "This ticker may not have XBRL-tagged filings on EDGAR."
                )
            else:
                st.session_state["ticker"] = ticker
                st.session_state["company_name"] = name
                st.session_state["metrics_list"] = metrics_list
                st.session_state["ratios_list"] = ratios_list
                st.success(
                    f"Loaded {len(metrics_list)} year(s) of 10-K data for **{name}** ({ticker})"
                )
                st.info("Navigate to **Metrics**, **Ratios**, or **Export** using the sidebar.")
        except ValueError as e:
            st.error(str(e))
        except Exception as e:
            st.error(f"Error fetching data: {e}")
elif submitted:
    st.warning("Please enter a ticker symbol.")

# Show what's currently loaded
if "ticker" in st.session_state:
    st.markdown("---")
    st.markdown(
        f"**Currently loaded:** {st.session_state['company_name']} "
        f"({st.session_state['ticker']}) — "
        f"{len(st.session_state['metrics_list'])} years"
    )
