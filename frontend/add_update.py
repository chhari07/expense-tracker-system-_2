import streamlit as st
from datetime import datetime
import requests

API_URL = "http://127.0.0.1:8000"  # ✅ better than localhost


def add_update_tab():
    selected_date = st.date_input(
        "Enter Date",
        datetime(2024, 8, 1),
        label_visibility="collapsed"
    )

    # 🔥 SAFE API CALL
    try:
        response = requests.get(
            f"{API_URL}/expenses/{selected_date}",
            timeout=5
        )

        if response.status_code == 200:
            try:
                existing_expenses = response.json()
            except:
                st.error("Invalid response from backend")
                existing_expenses = []
        else:
            st.error(f"API Error: {response.status_code}")
            existing_expenses = []

    except requests.exceptions.ConnectionError:
        st.error("❌ Backend not running (start FastAPI server)")
        existing_expenses = []

    except requests.exceptions.Timeout:
        st.error("⏳ Request timed out")
        existing_expenses = []

    # ---------------- UI ----------------

    categories = ["Rent", "Food", "Shopping", "Entertainment", "Other"]

    with st.form(key="expense_form"):
        col1, col2, col3 = st.columns(3)
        with col1:
            st.text("Amount")
        with col2:
            st.text("Category")
        with col3:
            st.text("Notes")

        expenses = []

        for i in range(5):
            if i < len(existing_expenses):
                amount = existing_expenses[i].get('amount', 0.0)
                category = existing_expenses[i].get("category", "Shopping")
                notes = existing_expenses[i].get("notes", "")
            else:
                amount = 0.0
                category = "Shopping"
                notes = ""

            col1, col2, col3 = st.columns(3)

            with col1:
                amount_input = st.number_input(
                    label="Amount",
                    min_value=0.0,
                    step=1.0,
                    value=float(amount),
                    key=f"amount_{i}",
                    label_visibility="collapsed"
                )

            with col2:
                category_input = st.selectbox(
                    label="Category",
                    options=categories,
                    index=categories.index(category)
                    if category in categories else 0,
                    key=f"category_{i}",
                    label_visibility="collapsed"
                )

            with col3:
                notes_input = st.text_input(
                    label="Notes",
                    value=notes,
                    key=f"notes_{i}",
                    label_visibility="collapsed"
                )

            expenses.append({
                'amount': amount_input,
                'category': category_input,
                'notes': notes_input
            })

        submit_button = st.form_submit_button("Save")

        if submit_button:
            filtered_expenses = [
                expense for expense in expenses if expense['amount'] > 0
            ]

            try:
                response = requests.post(
                    f"{API_URL}/expenses/{selected_date}",
                    json=filtered_expenses,
                    timeout=5
                )

                if response.status_code == 200:
                    st.success("Expenses updated successfully!")
                else:
                    st.error(f"Update failed: {response.text}")

            except requests.exceptions.ConnectionError:
                st.error("❌ Backend not running")

            except requests.exceptions.Timeout:
                st.error("⏳ Request timed out")