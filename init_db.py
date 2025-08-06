import sqlite3

DB_FILE = "receipts.db"
RECEIPT_TABLE = "receipts"
REPORT_TABLE = "reports"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()

    # Create receipts table if not exists
    c.execute(f"""
        CREATE TABLE IF NOT EXISTS {RECEIPT_TABLE} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            receipt_name TEXT,
            merchant_name TEXT,
            amount TEXT,
            date TEXT,
            time TEXT,
            currency TEXT,
            payment_method TEXT
        )
    """)

    # Create reports table if not exists
    c.execute(f"""
        CREATE TABLE IF NOT EXISTS {REPORT_TABLE} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_name TEXT,
            receipt_ids TEXT,
            status TEXT DEFAULT 'Not Started'
        )
    """)

    # Optionally: create other required tables here (e.g., matched_reports)

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("✅ Database initialized successfully.")
