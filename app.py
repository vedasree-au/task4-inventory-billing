import streamlit as st
import mysql.connector
import pandas as pd
from datetime import date

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="au@12345678",
        database="inventory_db"
    )

st.title("🏪 Inventory Management System")

menu = st.sidebar.selectbox(
    "Menu",
    ["Add Product", "View Products", "Daily Sales"]
)

# ---------- ADD PRODUCT ----------
if menu == "Add Product":
    st.subheader("Add Product")

    name = st.text_input("Product Name")
    price = st.number_input("Price", min_value=0.0)
    stock = st.number_input("Stock Quantity", min_value=0)

    if st.button("Add Product"):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO products (name, price, stock) VALUES (%s, %s, %s)",
            (name, float(price), int(stock))
        )
        conn.commit()
        conn.close()
        st.success("Product added successfully")

# ---------- VIEW PRODUCTS ----------
elif menu == "View Products":
    st.subheader("Available Products")

    conn = get_connection()
    df = pd.read_sql("SELECT * FROM products", conn)
    conn.close()

    if not df.empty:
        st.dataframe(df)
    else:
        st.warning("No products found")

# ---------- DAILY SALES ----------
elif menu == "Daily Sales":
    st.subheader("Daily Sales Summary")

    today = date.today()
    conn = get_connection()
    df = pd.read_sql(
        "SELECT * FROM bills WHERE bill_date=%s",
        conn,
        params=(today,)
    )
    conn.close()

    if not df.empty:
        total = df["total_amount"].sum()
        st.metric("Total Sales Today", f"₹ {total}")
        st.dataframe(df)
    else:
        st.warning("No sales today")
