
import streamlit as st
import requests
import pandas as pd

API_URL = "https://expense-system-for-u-1.onrender.com"


def months_tab():

    try:
        response = requests.get(
            f"{API_URL}/monthly_summary/",
            timeout=10
        )

        if response.status_code == 404:
            st.warning("No monthly expense data found.")
            return

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, dict) or not data:
            st.warning("No monthly data available.")
            return

        df = pd.DataFrame(data).T
        df.index.name = "Month Name"
        df = df.reset_index()

        df.rename(columns={
            "Total": "Total",
            "Percentage": "Percentage"
        }, inplace=True)

        df_sorted = df.sort_values(
            by="Month Name",
            ascending=False
        )

        st.title("Monthly Expense Breakdown")

        st.bar_chart(
            data=df_sorted.set_index("Month Name")["Percentage"],
            height=500,
            width="stretch"
        )

        df_sorted["Total"] = df_sorted["Total"].map("{:.2f}".format)

        df_sorted["Percentage"] = df_sorted["Percentage"].map(
            "{:.2f}%".format
        )

        st.table(df_sorted)

    except requests.exceptions.ConnectionError:
        st.error("Unable to connect to backend server.")

    except requests.exceptions.Timeout:
        st.error("Request timed out. Please try again.")

    except requests.exceptions.HTTPError as e:
        st.error(f"API Error: {e}")

    except requests.exceptions.RequestException:
        st.error("An unexpected request error occurred.")

    except (ValueError, KeyError, TypeError):
        st.error("Invalid monthly summary data received.")
