import sqlite3

DB_FILE = "receipts.db"

sample_data = [
    ("Macola Receipt", "CIN123", "16.70", "2024-06-24"),
    ("Pizza Cut Receipt", "CIN456", "8.50", "2024-06-22"),
    ("Restoran Receipt", "CIN789", "12.00", "2024-06-20")
]

conn = sqlite3.connect(DB_FILE)
c = conn.cursor()

# Create table if not exists
c.execute('''
    CREATE TABLE IF NOT EXISTS receipts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        receipt_name TEXT,
        cin TEXT,
        amount TEXT,
        date_of_deposit TEXT
    )
''')

# Insert sample receipts
c.executemany('INSERT INTO receipts (receipt_name, cin, amount, date_of_deposit) VALUES (?, ?, ?, ?)', sample_data)

conn.commit()
conn.close()

print("✅ Mock receipts inserted.")
