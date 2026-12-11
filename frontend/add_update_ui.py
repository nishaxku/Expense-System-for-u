
import streamlit as st
from datetime import datetime
import requests

API_URL = "https://expense-system-for-u-1.onrender.com"


def add_update_tab():

    selected_date = st.date_input(
        "Enter date",
        datetime(2025, 8, 12),
        label_visibility="collapsed"
    )

    date_key = selected_date.isoformat()

    # Fetch existing expenses
    try:
        response = requests.get(
            f"{API_URL}/expenses/{date_key}",
            timeout=10
        )

        if response.status_code == 200:
            existing_expenses = response.json()

        elif response.status_code == 404:
            existing_expenses = []

        else:
            st.error(
                f"Failed to retrieve expenses: {response.text}"
            )
            existing_expenses = []

    except requests.exceptions.ConnectionError:
        st.error("Unable to connect to backend. Please start the FastAPI server.")
        existing_expenses = []

    except requests.exceptions.Timeout:
        st.error("Request timed out. Please try again.")

        existing_expenses = []

    except requests.exceptions.RequestException:
        st.exception("An unexpected error occurred while fetching expenses.")
        existing_expenses = []

    except ValueError:
        st.error("Invalid response received from server.")
        existing_expenses = []

    categories = ["rent", "shopping", "entertainment", "food", "others"]

    with st.form(key="expenses_form"):

        col1, col2, col3 = st.columns(3)

        with col1:
            st.subheader("Amounts")

        with col2:
            st.subheader("Categories")

        with col3:
            st.subheader("Notes")

        expenses = []

        for i in range(5):

            if i < len(existing_expenses):
                amount = existing_expenses[i]["amount"]
                category = existing_expenses[i]["category"]
                notes = existing_expenses[i]["note"]
            else:
                amount = 0.0
                category = "shopping"
                notes = ""

            col1, col2, col3 = st.columns(3)

            with col1:
                amount_input = st.number_input(
                    "Amounts",
                    min_value=0.0,
                    step=1.0,
                    value=float(amount),
                    key=f"amounts_{date_key}_{i}",
                    label_visibility="collapsed"
                )

            with col2:
                category_input = st.selectbox(
                    "Categories",
                    options=categories,
                    index=categories.index(category),
                    key=f"category_{date_key}_{i}",
                    label_visibility="collapsed"
                )

            with col3:
                notes_input = st.text_input(
                    "Notes",
                    value=notes,
                    key=f"notes_{date_key}_{i}",
                    label_visibility="collapsed"
                )

            expenses.append({
                "amount": amount_input,
                "category": category_input,
                "note": notes_input
            })

        submit_button = st.form_submit_button("Submit")

        if submit_button:

            filter_expenses = [
                expense for expense in expenses
                if expense["amount"] > 0
            ]

            try:
                response = requests.post(
                    f"{API_URL}/expenses/{date_key}",
                    json=filter_expenses,
                    timeout=10
                )

                if response.status_code == 200:
                    st.success("Expense updated successfully!")

                else:
                    st.error(
                        f"Failed to update expenses: {response.text}"
                    )

            except requests.exceptions.ConnectionError:
                st.error("Backend server is not running.")

            except requests.exceptions.Timeout:
                st.error("Request timed out. Please try again.")

            except requests.exceptions.RequestException:
                st.exception("An unexpected error occurred while updating expenses.")
