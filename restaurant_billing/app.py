from utils.db_utils import init_db
import pandas as pd
import sqlite3

def upload_menu(csv_file="data/menu.csv"):
    df = pd.read_csv(csv_file)
    conn = sqlite3.connect("db/restaurant.db")
    df.to_sql("menu", conn, if_exists="replace", index=False)
    conn.close()

if __name__ == "__main__":
    init_db()
    upload_menu()
    print("Database initialized and menu uploaded.")
