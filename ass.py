import streamlit as st
import pandas as pd
from datetime import datetime

st.title("CSV Cleaner APP")

required_cols = ["User_ID", "Transaction_Date", "Amount"]


if "step" not in st.session_state:
    st.session_state.step = 1
if "data" not in st.session_state:
    st.session_state.data = None

@st.cache_data
def read_csv(file):
    return pd.read_csv(file)

def go_next():
    st.session_state.step += 1

def go_back():
    st.session_state.step -= 1



if st.session_state.step == 1:
    st.header("Step 1: Upload CSV")

    file = st.file_uploader("Choose your file", type="csv")

    if file:
        st.session_state.data = read_csv(file)
        st.success("File uploaded successfully")
        st.dataframe(st.session_state.data.head(100))

        st.button("Next", on_click=go_next)


elif st.session_state.step == 2:
    st.header("Step 2: Match Columns")

    df = st.session_state.data
    new_names = {}

    for col in required_cols:
        selected = st.selectbox(f"Which column is {col}?", df.columns)
        new_names[selected] = col

    if st.button("Save Mapping"):
        st.session_state.data = df.rename(columns=new_names)
        st.success("Columns matched")
        go_next()

    st.button("Back", on_click=go_back)



elif st.session_state.step == 3:
    st.header("Step 3: Clean Data")

    df = st.session_state.data.copy()

   
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
    if df["Amount"].isna().sum() > 0:
        st.error("Some Amount values are not numbers")

   
    df["Transaction_Date"] = pd.to_datetime(df["Transaction_Date"], errors="coerce")
    if df["Transaction_Date"].isna().sum() > 0:
        st.error("Some dates are invalid")

    if st.checkbox("Remove duplicate rows"):
        key = st.selectbox("Select duplicate key", df.columns)
        df = df.drop_duplicates(subset=key)
        st.success("Duplicates removed")

    if st.checkbox("Fill empty values"):
        value = st.text_input("Fill empty cells with", "0")
        df = df.fillna(value)
        st.success("Empty values filled")

    if st.checkbox("Add Adjusted Amount"):
        multiplier = st.number_input("Multiplier", value=1.18)
        df["Adjusted_Amount"] = df["Amount"] * multiplier
        st.success("Adjusted Amount added")

    st.session_state.data = df

    st.dataframe(df.head(100))

    st.button("Back", on_click=go_back)
    st.button("Next", on_click=go_next)



elif st.session_state.step == 4:
    st.header("Step 4: Download Result")

    df = st.session_state.data

    file_name = f"cleaned_file_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    st.dataframe(df.head(100))

    st.download_button(
        "Download CSV",
        df.to_csv(index=False).encode("utf-8"),
        file_name=file_name,
        mime="text/csv"
    )

    st.button("Back", on_click=go_back)