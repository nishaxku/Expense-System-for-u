
import streamlit as st
from add_update_ui import add_update_tab
from analytics_ui import analytics_tab
from month_summary_ui import months_tab
from all_expenses_ui import all_expenses_tab

st.title("Expense Tracking System")

tab1, tab2, tab3, tab4 = st.tabs([
    "Add/Update",
    "Analytics",
    "Analytics By Months",
    "All Expenses"
])

with tab1:
    try:
        add_update_tab()
    except Exception as e:
        st.error(f"Add/Update Error: {e}")

with tab2:
    try:
        analytics_tab()
    except Exception as e:
        st.error(f"Analytics Error: {e}")

with tab3:
    try:
        months_tab()
    except Exception as e:
        st.error(f"Monthly Summary Error: {e}")

with tab4:
    try:
        all_expenses_tab()
    except Exception as e:
        st.error(f"All Expenses Error: {e}")