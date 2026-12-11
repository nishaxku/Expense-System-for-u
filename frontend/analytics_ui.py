
import streamlit as st
from datetime import datetime
import requests
import pandas as pd

API_URL = "https://expense-system-for-u-1.onrender.com"


def analytics_tab():

    col1, col2 = st.columns(2)

    with col1:
        start_date = st.date_input(
            "Start date",
            datetime(2025, 8, 1)
        )

    with col2:
        end_date = st.date_input(
            "End date",
            datetime(2025, 8, 30)
        )

    if st.button("Get Analytics"):

        # Validate date range
        if start_date > end_date:
            st.error("Start date cannot be after end date.")
            return

        payload = {
            "start_date": start_date.strftime("%Y-%m-%d"),
            "end_date": end_date.strftime("%Y-%m-%d")
        }

        try:
            response = requests.get(
                f"{API_URL}/analytics/",
                params=payload,
                timeout=10
            )

            if response.status_code == 404:
                st.warning("No expense data found for this date range.")
                return

            response.raise_for_status()

            data_response = response.json()

            if not isinstance(data_response, dict) or not data_response:
                st.warning("No analytics data available.")
                return

            data = {
                "Category": list(data_response.keys()),

                "Total": [
                    data_response[category]["Total"]
                    for category in data_response
                ],

                "Percentage": [
                    data_response[category]["percentage"]
                    for category in data_response
                ]
            }

            df = pd.DataFrame(data)

            df_sorted = df.sort_values(
                by="Percentage",
                ascending=False
            )

            st.title("Expense Breakdown By Category")

            st.bar_chart(
                data=df_sorted.set_index("Category")["Percentage"],
                height=500
            )

            df_sorted["Total"] = df_sorted["Total"].map("{:.2f}".format)

            df_sorted["Percentage"] = df_sorted["Percentage"].map(
                "{:,.2f}".format
            )

            st.table(df_sorted)

        except requests.exceptions.ConnectionError:
            st.error("Unable to connect to backend server.")

        except requests.exceptions.Timeout:
            st.error("Request timed out. Please try again.")

        except requests.exceptions.HTTPError as e:
            st.error(f"API error: {e}")

        except requests.exceptions.RequestException:
            st.error("An unexpected request error occurred.")

        except (ValueError, KeyError, TypeError):
            st.error("Invalid analytics data received from server.")
