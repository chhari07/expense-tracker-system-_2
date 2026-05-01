import streamlit as st
import requests
import pandas as pd

API_URL = "http://127.0.0.1:8000"  # better than localhost


def analytics_months_tab():
    st.title("Expense Breakdown By Months")

    try:
        response = requests.get(f"{API_URL}/monthly_summary/")

        # 🔍 Check response status
        if response.status_code != 200:
            st.error(f"API Error: {response.status_code}")
            st.text(response.text)
            return

        # 🔍 Try parsing JSON safely
        try:
            monthly_summary = response.json()
        except Exception:
            st.error("Invalid JSON response from backend")
            st.text(response.text)
            return

        # 🔍 Handle empty data
        if not monthly_summary:
            st.warning("No data available")
            return

        # 📊 Convert to DataFrame
        df = pd.DataFrame(monthly_summary)

        df.rename(columns={
            "expense_month": "Month Number",
            "month_name": "Month Name",
            "total": "Total"
        }, inplace=True)

        df_sorted = df.sort_values(by="Month Number", ascending=False)
        df_sorted.set_index("Month Number", inplace=True)

        # 📈 Chart
        st.bar_chart(
            data=df_sorted.set_index("Month Name")['Total'],
            use_container_width=True
        )

        # 📋 Table formatting
        df_sorted["Total"] = df_sorted["Total"].map("{:.2f}".format)
        st.table(df_sorted.sort_index())

    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to backend. Is FastAPI running?")