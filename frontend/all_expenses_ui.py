
import streamlit as st
import requests
import pandas as pd

API_URL = "https://expense-system-for-u-1.onrender.com"


def all_expenses_tab():

    st.title("All Expenses")

    try:
        response = requests.get(
            f"{API_URL}/all_expenses/",
            timeout=10
        )

        if response.status_code == 404:
            st.info("No expenses found.")
            return

        response.raise_for_status()

        data = response.json()

        if not data:
            st.info("No expenses available.")
            return

        df = pd.DataFrame(data)

        df["expense_date"] = pd.to_datetime(
            df["expense_date"]
        ).dt.strftime("%Y-%m-%d")

        df = df.sort_values(
            by="expense_date",
            ascending=False
        )

        # Hide database ID and add serial number
        df = df.drop(columns=["id"])
        df.insert(0, "S.No.", range(1, len(df) + 1))

        st.dataframe(
            df,
            width="stretch",
            hide_index=True
        )

        st.metric(
            "Total Expenses",
            len(df)
        )

        st.metric(
            "Total Amount",
            f"₹{df['amount'].sum():,.2f}"
        )

    except requests.exceptions.ConnectionError:
        st.error("Unable to connect to backend.")

    except requests.exceptions.Timeout:
        st.error("Request timed out.")

    except requests.exceptions.HTTPError as e:
        st.error(f"API Error: {e}")

    except requests.exceptions.RequestException:
        st.error("Unexpected request error occurred.")

    except (ValueError, KeyError, TypeError):
        st.error("Invalid expense data received.")
