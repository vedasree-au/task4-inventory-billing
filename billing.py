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

st.title("🧾 Billing System")

conn = get_connection()
products = pd.read_sql("SELECT * FROM products", conn)
conn.close()

if products.empty:
    st.warning("No products available")
else:
    product = st.selectbox(
        "Select Product",
        products["name"]
    )

    product_row = products[products["name"] == product].iloc[0]
    quantity = st.number_input(
        "Quantity",
        min_value=1,
        max_value=int(product_row["stock"])
    )

    if st.button("Generate Bill"):
        total = float(product_row["price"]) * int(quantity)
        today = date.today()

        conn = get_connection()
        cursor = conn.cursor()

        # Insert bill
        cursor.execute(
            "INSERT INTO bills (bill_date, total_amount) VALUES (%s, %s)",
            (today, total)
        )
        bill_id = cursor.lastrowid

        # Insert bill items
        cursor.execute(
            "INSERT INTO bill_items (bill_id, product_id, quantity) VALUES (%s, %s, %s)",
            (bill_id, int(product_row["id"]), int(quantity))
        )

        # Update stock
        new_stock = int(product_row["stock"]) - int(quantity)
        cursor.execute(
            "UPDATE products SET stock=%s WHERE id=%s",
            (new_stock, int(product_row["id"]))
        )

        conn.commit()
        conn.close()

        st.success("Bill generated successfully")
        st.write("Total Amount: ₹", total)
