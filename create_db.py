import sqlite3

def create_tables():
    conn = sqlite3.connect('receipts.db')
    c = conn.cursor()
    
    # Create receipts table with merchant_name column
    c.execute('''
        CREATE TABLE IF NOT EXISTS receipts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            merchant_name TEXT,
            date TEXT,
            amount REAL,
            category TEXT,
            receipt_image_path TEXT,
            extracted_text TEXT,
            status TEXT,
            user_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

if __name__ == "__main__":
    create_tables()