import streamlit as st
import pandas as pd
import json
from datetime import datetime

# ---------------- FILE HANDLING ---------------- #

def load_data():
    try:
        with open("data.json", "r") as f:
            return json.load(f)
    except:
        return []

def save_data(data):
    with open("data.json", "w") as f:
        json.dump(data, f)

# ---------------- LOAD DATA ---------------- #

records = load_data()

st.title("🧺 Dhobi Data Analysis Dashboard")

# ---------------- ADD RECORD ---------------- #

st.header("➕ Add Clothes")

with st.form("add_form"):
    item = st.text_input("Item (Shirt, Pant, Saree)")
    count = st.number_input("Count", min_value=1)
    given_date = st.date_input("Given Date")
    return_date = st.date_input("Expected Return Date")
    price = st.number_input("Price per item", min_value=0)

    submit = st.form_submit_button("Add Record")

    if submit:
        record = {
            "item": item,
            "count": count,
            "given_date": str(given_date),
            "return_date": str(return_date),
            "actual_return_date": "",
            "price_per_item": price,
            "status": "Pending"
        }

        records.append(record)
        save_data(records)
        st.success("Record Added Successfully!")

# ---------------- DISPLAY DATA ---------------- #

st.header("📋 All Records")

if records:
    df = pd.DataFrame(records)
    st.dataframe(df)
else:
    st.warning("No records yet")

# ---------------- MARK RETURNED ---------------- #

st.header("🔄 Mark as Returned")

pending_items = [r["item"] for r in records if r["status"] == "Pending"]

if pending_items:
    selected_item = st.selectbox("Select Item", pending_items)
    actual_date = st.date_input("Actual Return Date")

    if st.button("Mark Returned"):
        for r in records:
            if r["item"] == selected_item and r["status"] == "Pending":
                r["status"] = "Returned"
                r["actual_return_date"] = str(actual_date)

        save_data(records)
        st.success("Updated Successfully!")
else:
    st.info("No pending items")

# ---------------- DELETE ---------------- #

st.header("❌ Delete Record")

all_items = [r["item"] for r in records]

if all_items:
    delete_item = st.selectbox("Select Item to Delete", all_items)

    if st.button("Delete"):
        records = [r for r in records if r["item"] != delete_item]
        save_data(records)
        st.warning("Deleted Successfully!")
else:
    st.info("No records to delete")

# ---------------- SEARCH ---------------- #

st.header("🔍 Search by Date")

search_date = st.date_input("Search Given Date")

if st.button("Search"):
    results = [r for r in records if r["given_date"] == str(search_date)]

    if results:
        st.write(pd.DataFrame(results))
    else:
        st.warning("No records found")

# ---------------- ANALYSIS ---------------- #

st.header("📊 Data Analysis")

if records:
    df = pd.DataFrame(records)

    df["total"] = df["count"] * df["price_per_item"]

    st.subheader("💰 Total Cost")
    st.write(df["total"].sum())

    st.subheader("👕 Most Common Item")
    st.write(df["item"].value_counts())

    # Delay analysis
    delay = 0
    for _, r in df.iterrows():
        if r["status"] == "Returned" and r["actual_return_date"]:
            exp = datetime.strptime(r["return_date"], "%Y-%m-%d")
            act = datetime.strptime(r["actual_return_date"], "%Y-%m-%d")
            if act > exp:
                delay += 1

    st.subheader("⏱ Delayed Returns")
    st.write(delay)

    # Graph
    st.subheader("📈 Clothes Frequency")
    st.bar_chart(df["item"].value_counts())

else:
    st.warning("No data to analyze")