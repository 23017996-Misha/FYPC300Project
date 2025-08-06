import sqlite3
import pandas as pd

conn = sqlite3.connect("receipts.db")
df = pd.read_sql_query("SELECT * FROM matched_reports", conn)
print(df)
conn.close()