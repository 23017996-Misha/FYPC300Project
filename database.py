import sqlite3

# Initialize database and create table if not exists
def init_db():
    conn = sqlite3.connect("receipts.db")
    c = conn.cursor()
    c.execute("""
CREATE TABLE IF NOT EXISTS matched_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bank_date TEXT,
    bank_amount REAL,
    bank_cin TEXT,
    receipt_id TEXT,
    receipt_date TEXT,
    receipt_amount REAL,
    receipt_cin TEXT,
    comment TEXT,
    status TEXT DEFAULT 'Pending'
)
""")
    conn.commit()
    conn.close()

# Save new receipt
def save_receipt_to_db(data):
    conn = sqlite3.connect("receipts.db")
    c = conn.cursor()
    c.execute("""
        INSERT INTO receipts (
            cin, ack_number, assessment_year, financial_year,
            major_head, minor_head, amount, deposit_date,
            gateway, payment_mode, name, tan, pan,
            bank_ref, challan_no
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data.get("CIN"),
        data.get("Acknowledgement Number"),
        data.get("Assessment Year"),
        data.get("Financial Year"),
        data.get("Major Head"),
        data.get("Minor Head"),
        data.get("Amount"),
        data.get("Date of Deposit"),
        data.get("Payment Gateway"),
        data.get("Mode of Payment"),
        data.get("Name"),
        data.get("TAN"),
        data.get("PAN"),
        data.get("Bank Reference Number"),
        data.get("Challan No")
    ))
    conn.commit()
    conn.close()

# Get all receipt summaries
def get_all_receipts():
    conn = sqlite3.connect("receipts.db")
    c = conn.cursor()
    c.execute("SELECT id, cin, assessment_year, amount, date_of_deposit FROM receipts")
    rows = c.fetchall()
    conn.close()
    return rows  # ✅ This line is REQUIRED

# Get single receipt by ID
def get_receipt_by_id(receipt_id):
    conn = sqlite3.connect("receipts.db")
    c = conn.cursor()
    c.execute("SELECT * FROM receipts WHERE id=?", (receipt_id,))
    row = c.fetchone()
    columns = [desc[0] for desc in c.description]
    conn.close()
    return dict(zip(columns, row)) if row else None

# Update a receipt
def update_receipt_by_id(receipt_id, data):
    conn = sqlite3.connect("receipts.db")
    c = conn.cursor()
    c.execute("""
        UPDATE receipts SET
            cin=?, ack_number=?, assessment_year=?, financial_year=?,
            major_head=?, minor_head=?, amount=?, deposit_date=?,
            gateway=?, payment_mode=?, name=?, tan=?, pan=?,
            bank_ref=?, challan_no=?
        WHERE id=?
    """, (
        data.get("cin"), data.get("ack_number"), data.get("assessment_year"), data.get("financial_year"),
        data.get("major_head"), data.get("minor_head"), data.get("amount"), data.get("deposit_date"),
        data.get("gateway"), data.get("payment_mode"), data.get("name"), data.get("tan"), data.get("pan"),
        data.get("bank_ref"), data.get("challan_no"), receipt_id
    ))
    conn.commit()
    conn.close()

# Delete a receipt
def delete_receipt_by_id(receipt_id):
    conn = sqlite3.connect("receipts.db")
    c = conn.cursor()
    c.execute("DELETE FROM receipts WHERE id=?", (receipt_id,))
    conn.commit()
    conn.close()
