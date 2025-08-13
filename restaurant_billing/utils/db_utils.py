import sqlite3

def init_db():
    conn = sqlite3.connect("db/restaurant.db")
    c = conn.cursor()

    # Create menu table
    c.execute('''
        CREATE TABLE IF NOT EXISTS menu (
            item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT,
            category TEXT,
            price REAL,
            gst_rate REAL
        )
    ''')

    # Create orders table with customer_email support
    c.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_type TEXT,
            total REAL,
            gst REAL,
            discount REAL,
            payment_method TEXT,
            timestamp TEXT,
            customer_email TEXT
        )
    ''')

    # Create order_items table
    c.execute('''
        CREATE TABLE IF NOT EXISTS order_items (
            order_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            item_name TEXT,
            quantity INTEGER,
            price REAL,
            gst REAL,
            FOREIGN KEY(order_id) REFERENCES orders(order_id)
        )
    ''')

    conn.commit()
    conn.close()
