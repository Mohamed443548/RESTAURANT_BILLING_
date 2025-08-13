# RESTAURANT_BILLING_

# 🍽️ Restaurant Billing System (Streamlit + SQLite)

## 📌 Introduction
The **Restaurant Billing System** is a simple yet powerful billing application built with **Python**, **Streamlit**, and **SQLite3**.  
It allows restaurant staff to manage dine-in and takeaway orders, calculate GST and discounts, store order history, and export bills as CSV/PDF.  
It also supports **emailing bills** to customers.

---

## 📜 Features
- 📋 **New Order Entry** – Add multiple menu items with quantities.
- 🏠 **Order Types** – Dine-in or Takeaway.
- 💰 **Billing Features** – GST calculation, discounts, and multiple payment modes (UPI/Cash).
- 📂 **Order History** – View past orders and export to CSV.
- 📄 **Sample Bills Viewer** – Display stored bills from JSON.
- 📧 **Email PDF Bills** – Send bills to customers directly.
- 🖨️ **PDF Export** – Generate and print bills.


---

## 🛠 Tools Used
- **Python 3**
- **Streamlit** – For interactive UI.
- **SQLite3** – Lightweight database.
- **Pandas** – Data handling.
- **fpdf** – PDF generation.
- **smtplib** – Sending email.
- **JSON** – For sample bills storage.

---

## 📂 Project Structure

restaurant_billing/
├── app.py
├── ui/
│ └── main_ui.py
├── utils/
│ ├── db_utils.py
│ └── calculator.py
├── data/
│ ├── menu.csv
│ ├── sample_bills.json
│ └── sales_report.csv
├── db/
│ └── restaurant.db
└── README.md




---

## ⚙️ Installation & Setup
1. **Clone or copy the project folder** to your system.
2. **Open terminal** in the project folder.
3. Install required dependencies:
   ```bash
   pip install -r requirements.txt

**RUN STREAMLIT APP**
streamlit run ui/main_ui.py




🧪 Dummy Test Bills Included
The project includes 5 sample bills for testing:

Multiple items order.

GST only.

GST + Discount.

UPI Payment.

Edge case: No items.

📌 Steps Involved in Building
Designing the database schema (SQLite).

Creating the menu and order management functions.

Implementing GST and discount calculation logic.

Adding PDF export and email functionality.

Testing with sample bills.

✅ Conclusion
This project demonstrates how a real-world restaurant billing system can be built using Python and Streamlit.
It’s easy to use, lightweight, and extendable for more features like inventory management, WhatsApp integration, or cloud database support.

📧 Author
MOHAMED IDRISH
💻 Built with using Python & Streamlit
