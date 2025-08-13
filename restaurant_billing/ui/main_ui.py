import streamlit as st  
import sqlite3
import pandas as pd
from datetime import datetime
import sys
import os
import csv
from io import StringIO
import json
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from io import BytesIO

# Add parent path to import utils
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils.calculator import calculate_bill
from utils.email_sender import send_bill_email  # ✅ New import for email

# Connect to database
conn = sqlite3.connect("db/restaurant.db", check_same_thread=False)

# -------- CSV Download Fix --------
def clean_value(val):
    if isinstance(val, bytes):
        try:
            return val.decode('utf-8')
        except:
            return str(val)
    return val

def download_orders_csv(conn):
    cursor = conn.cursor()
    cursor.execute('''
        SELECT o.id as order_id, o.timestamp, o.order_type, o.payment_method,
               oi.item_name, oi.quantity, oi.price, oi.gst, o.total, o.discount
        FROM orders o
        JOIN order_items oi ON o.id = oi.order_id
        ORDER BY o.id DESC
    ''')
    data = cursor.fetchall()
    headers = [desc[0] for desc in cursor.description]

    cleaned_data = [[clean_value(cell) for cell in row] for row in data]

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(headers)
    writer.writerows(cleaned_data)

    st.download_button(
        label="⬇️ Download Order History as CSV",
        data=output.getvalue(),
        file_name="order_history.csv",
        mime="text/csv"
    )

def download_sales_report_csv(conn):
    cursor = conn.cursor()
    cursor.execute('''
        SELECT 
            DATE(timestamp) as order_date,
            COUNT(*) as total_orders,
            SUM(total) as total_sales,
            SUM(gst) as total_gst,
            SUM(discount) as total_discount
        FROM orders
        GROUP BY DATE(timestamp)
        ORDER BY order_date DESC
    ''')
    data = cursor.fetchall()
    headers = [desc[0] for desc in cursor.description]

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(headers)
    writer.writerows(data)

    os.makedirs("data", exist_ok=True)
    with open("data/sales_report.csv", "w", newline="", encoding="utf-8") as f:
        f.write(output.getvalue())

    st.download_button(
        label="📊 Download Daily Sales Report (CSV)",
        data=output.getvalue(),
        file_name="sales_report.csv",
        mime="text/csv"
    )

def generate_pdf(order_id, order_type, payment, items_df, total, discount):
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    c.setFont("Helvetica-Bold", 14)
    c.drawString(100, height - 50, f"🧾 Order Receipt - ID #{order_id}")
    c.setFont("Helvetica", 12)
    c.drawString(100, height - 80, f"Order Type: {order_type}")
    c.drawString(100, height - 100, f"Payment Method: {payment}")
    c.drawString(100, height - 120, f"Total: ₹{total}")
    c.drawString(100, height - 140, f"Discount: ₹{discount}")

    c.drawString(100, height - 170, "Items:")
    y = height - 190
    for index, row in items_df.iterrows():
        line = f"{row['item']} (x{row['qty']}) - ₹{row['price']} (+₹{row['gst']} GST)"
        c.drawString(100, y, line)
        y -= 20

    c.save()
    buffer.seek(0)
    return buffer

# Page Title and Tabs
st.title("🍽️ Restaurant Billing System")
tab1, tab2, tab3 = st.tabs(["🧾 New Order", "📜 Order History", "📂 Sample Bills Viewer"])

# -------------------- TAB 1: New Order --------------------
with tab1:
    st.sidebar.title("Order Details")
    order_type = st.sidebar.radio("Order Type", ["Dine-In", "Takeaway"])
    payment_method = st.sidebar.selectbox("Payment Method", ["Cash", "Card", "UPI"])

    discount_type = st.sidebar.selectbox("Discount Type", ["None", "Flat ₹", "Percentage %"])
    discount_value = 0
    if discount_type == "Flat ₹":
        discount_value = st.sidebar.number_input("Discount Amount (₹)", min_value=0, max_value=500, value=0)
    elif discount_type == "Percentage %":
        discount_value = st.sidebar.slider("Discount (%)", 0, 50, 0)

    customer_email = st.sidebar.text_input("📧 Enter Customer Email (optional)")  # ✅ Email input

    menu_df = pd.read_sql_query("SELECT * FROM menu", conn)
    quantities = {}

    st.header("📋 Menu")
    for idx, row in menu_df.iterrows():
        qty = st.number_input(f"{row['item_name']} - ₹{row['price']}", 0, 10, key=row['item_name'])
        if qty > 0:
            quantities[row['item_name']] = qty

    if st.button("🧾 Generate Bill"):
        if not quantities:
            st.error("❌ Please select at least one item.")
        else:
            bill, bill_items = calculate_bill(quantities, menu_df, discount_type, discount_value)

            st.subheader("💰 Bill Summary")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Subtotal", f"₹{bill['subtotal']}")
            col2.metric("GST", f"₹{round(bill['gst_total'], 2)}")
            col3.metric("Discount", f"-₹{bill['discount']}")
            col4.metric("Final Total", f"₹{round(bill['final_total'], 2)}")
            st.markdown("---")

            st.subheader("🧾 Ordered Items")
            bill_items_df = pd.DataFrame(bill_items)
            st.dataframe(bill_items_df, use_container_width=True)

            cursor = conn.cursor()
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute('''
                INSERT INTO orders (order_type, total, gst, discount, payment_method, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (order_type, bill['final_total'], bill['gst_total'], bill['discount'], payment_method, now))
            order_id = cursor.lastrowid

            st.markdown(f"### 🧾 Order ID: #{order_id}")

            for item in bill_items:
                cursor.execute('''
                    INSERT INTO order_items (order_id, item_name, quantity, price, gst)
                    VALUES (?, ?, ?, ?, ?)
                ''', (order_id, item['item'], item['qty'], item['price'], item['gst']))

            conn.commit()
            st.success(f"✅ Order #{order_id} saved!")

            pdf_buffer = generate_pdf(order_id, order_type, payment_method, bill_items_df, bill['final_total'], bill['discount'])
            st.download_button(
                label="⬇️ Download PDF Receipt",
                data=pdf_buffer,
                file_name=f"order_{order_id}.pdf",
                mime="application/pdf"
            )

            if customer_email:  # ✅ Send email with PDF
                pdf_buffer.seek(0)
                with open(f"temp_order_{order_id}.pdf", "wb") as f:
                    f.write(pdf_buffer.read())
                sent = send_bill_email(
                    customer_email,
                    subject="🧾 Your Restaurant Bill",
                    body=f"Thank you! Here is your bill. Total: ₹{bill['final_total']}",
                    attachment_path=f"temp_order_{order_id}.pdf"
                )
                if sent:
                    st.success("📧 Bill emailed to customer!")
                else:
                    st.error("❌ Failed to send email.") 

# -------------------- TAB 2: Order History --------------------
with tab2:
    st.subheader("📜 Order History")
    order_filter = st.selectbox("Filter by Order Type", ["All", "Dine-In", "Takeaway"])

    cursor = conn.cursor()
    if order_filter == "All":
        cursor.execute("SELECT * FROM orders ORDER BY id DESC")
    else:
        cursor.execute("SELECT * FROM orders WHERE order_type = ? ORDER BY id DESC", (order_filter,))
    orders = cursor.fetchall()

    all_order_rows = []

    if orders:
        for order in orders:
            order_id, order_type, total, gst, discount, payment, timestamp = order
            with st.expander(f"🧾 Order #{order_id} - {timestamp[:16]}"):
                cols = st.columns(4)
                cols[0].markdown(f"**Order Type:** {order_type}")
                cols[1].markdown(f"**Payment:** {payment}")
                cols[2].markdown(f"**Total:** ₹{total}")
                cols[3].markdown(f"**Discount:** ₹{discount}")

                cursor.execute("SELECT item_name, quantity, price, gst FROM order_items WHERE order_id = ?", (order_id,))
                items = cursor.fetchall()
                item_df = pd.DataFrame(items, columns=["Item", "Qty", "Price", "GST"])
                st.dataframe(item_df, use_container_width=True)

                for item in items:
                    all_order_rows.append({
                        "Order ID": order_id,
                        "Timestamp": timestamp,
                        "Order Type": order_type,
                        "Payment": payment,
                        "Item": item[0],
                        "Qty": item[1],
                        "Price": item[2],
                        "GST": item[3],
                        "Total": total,
                        "Discount": discount
                    })

        download_orders_csv(conn)
        download_sales_report_csv(conn)
    else:
        st.info("No orders found yet.")

# -------------------- TAB 3: Sample Bills Viewer --------------------
with tab3:
    st.subheader("📂 Sample Bills from JSON")

    try:
        with open("data/sample_bills.json", "r") as f:

            data = json.load(f)

        for bill in data:
            with st.expander(f"🧾 Bill - {bill['timestamp']} ({bill['order_type']})"):
                st.markdown(f"**Order Type:** {bill['order_type']}")
                st.markdown(f"**Payment:** {bill['payment_method']}")

                items_df = pd.DataFrame(bill["items"])
                st.dataframe(items_df, use_container_width=True)

                st.markdown("---")
                st.metric("Total", f"₹{bill['total']}")
                st.metric("Discount", f"₹{bill['discount']}")

    except Exception as e:
        st.warning(f"⚠️ Error reading sample bills: {e}")
