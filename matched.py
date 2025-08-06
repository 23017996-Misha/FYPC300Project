import sqlite3
import pandas as pd

conn = sqlite3.connect("receipts.db")  # or "matched_reports.db" if that's your active DB

df = pd.read_sql_query("SELECT DISTINCT report_id FROM matched_reports", conn)
print("Available report_id values in matched_reports:")
print(df)

conn.close()
