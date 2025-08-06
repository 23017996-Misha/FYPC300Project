import sqlite3

conn = sqlite3.connect("receipts.db")
cursor = conn.cursor()

# Add columns if they don't already exist
columns = [
    "bank_date TEXT",
    "bank_amount TEXT",
    "currency TEXT",
    "payment_method TEXT",
    "merchant_name TEXT",
    "receipt_date TEXT",
    "receipt_amount TEXT",
    "receipt_name TEXT",
    "review_status TEXT",
    "auditor_comment TEXT"
]

for col in columns:
    try:
        cursor.execute(f"ALTER TABLE matched_reports ADD COLUMN {col}")
    except sqlite3.OperationalError:
        # Column already exists
        pass

conn.commit()
conn.close()
print("✅ matched_reports table updated.")
