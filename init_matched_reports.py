import sqlite3

conn = sqlite3.connect("receipts.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS matched_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    matched_name TEXT,
    report_id INTEGER,
    bank_date TEXT,
    bank_amount REAL,
    currency TEXT,
    payment_method TEXT,
    merchant_name TEXT,
    receipt_date TEXT,
    receipt_amount REAL,
    receipt_name TEXT,
    review_status TEXT,
    auditor_comment TEXT,
    status TEXT
);
""")

conn.commit()
conn.close()

print("✅ matched_reports table created.")