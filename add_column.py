import sqlite3

conn = sqlite3.connect("receipts.db")
cursor = conn.cursor()

# Add the missing column
cursor.execute("ALTER TABLE receipts ADD COLUMN receipt_name TEXT")

conn.commit()
conn.close()

print("✅ receipt_name column added!")
