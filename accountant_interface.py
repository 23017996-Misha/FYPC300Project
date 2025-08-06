# import gradio as gr
# import sqlite3
# import pandas as pd
# import fitz  # PyMuPDF
# import re

# DB_FILE = "receipts.db"

# # ---------------- PDF Extraction ---------------- #
# def extract_statement_data(pdf_file):
#     doc = fitz.open(pdf_file.name)
#     text = ""
#     for page in doc:
#         text += page.get_text()
#     text = re.sub(r'\n+', '\n', text)
#     text = re.sub(r'(?<=\d)\s+(?=\d)', '', text)

#     pattern = re.compile(r"(\d{2}-\d{2}-\d{4}).*?EUR.*?(\d{1,3}(?:[.,]\d{2}))", re.DOTALL)
#     rows = []
#     for match in pattern.findall(text):
#         date, amount = match
#         amount = amount.replace(',', '.')
#         rows.append({
#             "bank_date": date.strip(),
#             "bank_amount": float(amount),
#             "currency": "EUR",
#             "merchant_name": "MACOLA RESTORAN LINIJA",
#             "payment_method": "Visa",
#             "bank_time": ""
#         })
#     return pd.DataFrame(rows)

# # ---------------- Load Data ---------------- #
# def load_reports():
#     conn = sqlite3.connect(DB_FILE)
#     df = pd.read_sql_query("SELECT id, report_name, status, receipt_ids FROM reports", conn)
#     conn.close()
#     return df

# def load_receipts(receipt_ids):
#     conn = sqlite3.connect(DB_FILE)
#     placeholders = ",".join(["?"] * len(receipt_ids))
#     df = pd.read_sql_query(f"SELECT * FROM receipts WHERE id IN ({placeholders})", conn, params=receipt_ids)
#     conn.close()
#     return df

# # ---------------- Matching Logic ---------------- #
# def compare_fields(bank, receipt):
#     def status(b, r, label):
#         if not b or not r:
#             return "⚠️ Missing"
#         if label == "Amount":
#             try:
#                 b_val = round(float(str(b).replace(',', '.')), 2)
#                 r_val = round(float(str(r).replace(',', '.')), 2)
#                 return "✅" if b_val == r_val else "❌"
#             except:
#                 return "❌"
#         elif label == "Date":
#             return "✅" if re.sub(r"[^\d]", "", b)[-6:] in re.sub(r"[^\d]", "", r) else "❌"
#         elif label == "Merchant Name":
#             return "✅" if b.lower() == r.lower() else "⚠️ Slight mismatch"
#         else:
#             return "✅" if str(b).strip().lower() == str(r).strip().lower() else "❌"

#     return [
#         ["Merchant Name", bank["merchant_name"], receipt.get("merchant_name", "Missing"), status(bank["merchant_name"], receipt.get("merchant_name", ""), "Merchant Name")],
#         ["Amount", str(bank["bank_amount"]), str(receipt.get("amount", "Missing")), status(bank["bank_amount"], receipt.get("amount", ""), "Amount")],
#         ["Date", bank["bank_date"], receipt.get("date", "Missing"), status(bank["bank_date"], receipt.get("date", ""), "Date")],
#         ["Time", bank.get("bank_time", "—"), receipt.get("time", "Missing"), "⚠️ Time not in bank"],
#         ["Currency", bank["currency"], receipt.get("currency", "Missing"), status(bank["currency"], receipt.get("currency", ""), "Currency")],
#         ["Payment Method", bank["payment_method"], receipt.get("payment_method", "Missing"), status(bank["payment_method"], receipt.get("payment_method", ""), "Payment Method")]
#     ]

# # ---------------- Save Logic ---------------- #
# def submit_to_auditor(report_id, best_fields, best_receipt_name):
#     if best_fields is None or best_fields.empty or not best_receipt_name:
#         return "❌ No best match to submit."

#     conn = sqlite3.connect(DB_FILE)
#     cursor = conn.cursor()

#     cursor.execute("""
#         INSERT INTO matched_reports (
#             report_id, matched_name, bank_date, bank_amount, currency,
#             payment_method, merchant_name, receipt_date, receipt_amount,
#             receipt_name, review_status, auditor_comment
#         ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
#     """, (
#         report_id,
#         best_receipt_name,
#         best_fields.iloc[2,1],
#         float(str(best_fields.iloc[1,1]).replace(',', '.')),
#         best_fields.iloc[4,1],
#         best_fields.iloc[5,1],
#         best_fields.iloc[0,1],
#         best_fields.iloc[2,2],
#         float(str(best_fields.iloc[1,2]).replace(',', '.')),
#         best_fields.iloc[0,2],
#         "",
#         ""
#     ))

#     cursor.execute("UPDATE reports SET status = 'Submitted for Audit' WHERE id = ?", (report_id,))
#     conn.commit()
#     conn.close()

#     return "📤 Best matched receipt submitted to Auditor."

# # ---------------- Gradio UI ---------------- #
# def accountant_tab():
#     with gr.Blocks() as tab:
#         gr.Markdown("## 🧾 Bank Statement Matching (Field Comparison)")

#         with gr.Row():
#             report_dropdown = gr.Dropdown(label="Select Report to Match", choices=[])
#             refresh_btn = gr.Button("🔄 Refresh Reports")

#         statement_pdf = gr.File(label="Upload Bank Statement PDF", file_types=[".pdf"])
#         match_btn = gr.Button("⚖️ Match Expenses")

#         match_table = gr.Dataframe(headers=["Category", "Matching Receipt", "Comments"], datatype=["str"] * 3, interactive=False)
#         field_table = gr.Dataframe(headers=["Statement Row", "Field", "Bank Statement", "Receipt", "Match Status"], datatype=["str"] * 5, interactive=False)
#         best_match_text = gr.Textbox(label="Best Matched Receipt Summary", interactive=False)
#         best_field_table = gr.Dataframe(headers=["Field", "Bank Statement", "Receipt", "Match Status"], datatype=["str"] * 4, interactive=False)

#         notes = gr.Textbox(label="Submission Status")

#         submit_btn = gr.Button("📤 Submit to Auditor")

#         with gr.Column():
#             gr.Markdown("### 📥 Report Submission to Auditor")
#             report_table = gr.Dataframe(headers=["Id", "Report", "Status"], interactive=False)
#             refresh_reports = gr.Button("🔄 Refresh Submitted Reports")

#         def refresh_report_list():
#             df = load_reports()
#             filtered = df[df['status'].str.lower().isin(["submitted", "resubmitted"])]
#             return gr.update(choices=[f"{row['id']} - {row['report_name']}" for _, row in filtered.iterrows()])

#         def match_expenses(report_label, uploaded_pdf):
#             if not report_label or not uploaded_pdf:
#                 return [], [], "Please select a report and upload a PDF.", "", []

#             report_id = int(report_label.split(" - ")[0])
#             df = load_reports()
#             report_row = df[df['id'] == report_id].iloc[0]
#             receipt_ids = [int(x.strip()) for x in report_row["receipt_ids"].split(",") if x.strip().isdigit()]
#             receipts_df = load_receipts(receipt_ids)
#             statement_df = extract_statement_data(uploaded_pdf)

#             all_match_rows = []
#             full_field_table = []
#             used_receipt_ids = set()

#             best_overall_score = -1
#             best_match_fields = []
#             best_match_receipt_name = ""

#             for i, stmt in statement_df.iterrows():
#                 amount_matches = receipts_df[receipts_df["amount"].apply(lambda x: round(float(str(x).replace(',', '.')), 2)) == round(stmt["bank_amount"], 2)]
#                 if amount_matches.empty:
#                     match_info = "❌ No match found"
#                     comment = "Please verify manually"
#                     dummy = {"merchant_name": "—", "amount": "—", "date": "—", "time": "—", "currency": "—", "payment_method": "—"}
#                     fields = compare_fields(stmt, dummy)
#                     all_match_rows.append(["no match", match_info, comment])
#                     for row in fields:
#                         full_field_table.append([f"Row {i} - —"] + row)
#                     continue

#                 r = amount_matches.iloc[0]
#                 fields = compare_fields(stmt, r)
#                 used_receipt_ids.add(r["id"])
#                 match_info = f"✅ Matched: {r['receipt_name']} (Row {i})"
#                 comment = r.get('merchant_name', '')
#                 all_match_rows.append(["match", match_info, comment])
#                 for row in fields:
#                     full_field_table.append([f"Row {i} - {r.get('receipt_name', '—')}"] + row)

#                 best_score = sum(1 for _, _, _, s in fields if s == "✅")
#                 if best_score > best_overall_score:
#                     best_overall_score = best_score
#                     best_match_fields = fields
#                     best_match_receipt_name = f"Best Matched Receipt: {r['receipt_name']} (Statement Row {i})"

#             return all_match_rows, full_field_table, best_match_receipt_name, best_match_receipt_name, best_match_fields

#         def submit_handler(report_label, best_fields, best_receipt_name):
#             if not report_label:
#                 return "No report selected."
#             report_id = int(report_label.split(" - ")[0])
#             return submit_to_auditor(report_id, best_fields, best_receipt_name)

#         def reload_report_table():
#             df = load_reports()
#             return [[row["id"], row["report_name"], row["status"]] for _, row in df.iterrows()]

#         refresh_btn.click(fn=refresh_report_list, outputs=report_dropdown)
#         match_btn.click(fn=match_expenses, inputs=[report_dropdown, statement_pdf], outputs=[match_table, field_table, best_match_text, notes, best_field_table])
#         submit_btn.click(fn=submit_handler, inputs=[report_dropdown, best_field_table, best_match_text], outputs=notes)
#         refresh_reports.click(fn=reload_report_table, outputs=report_table)

#     return tab

# if __name__ == "__main__":
#     accountant_tab().launch()

# import gradio as gr
# import sqlite3
# import pandas as pd
# import fitz  # PyMuPDF
# import re

# DB_FILE = "receipts.db"

# # ---------------- PDF Extraction ---------------- #
# def extract_statement_data(pdf_file):
#     doc = fitz.open(pdf_file.name)
#     text = ""
#     for page in doc:
#         text += page.get_text()
#     text = re.sub(r'\n+', '\n', text)
#     text = re.sub(r'(?<=\d)\s+(?=\d)', '', text)

#     pattern = re.compile(r"(\d{2}-\d{2}-\d{4}).*?EUR.*?(\d{1,3}(?:[.,]\d{2}))", re.DOTALL)
#     rows = []
#     for match in pattern.findall(text):
#         date, amount = match
#         amount = amount.replace(',', '.')
#         rows.append({
#             "bank_date": date.strip(),
#             "bank_amount": float(amount),
#             "currency": "EUR",
#             "merchant_name": "MACOLA RESTORAN LINIJA",
#             "payment_method": "Visa",
#             "bank_time": ""
#         })
#     return pd.DataFrame(rows)

# # ---------------- Load Data ---------------- #
# def load_reports():
#     conn = sqlite3.connect(DB_FILE)
#     df = pd.read_sql_query("SELECT id, report_name, status, receipt_ids FROM reports", conn)
#     conn.close()
#     return df

# def load_receipts(receipt_ids):
#     conn = sqlite3.connect(DB_FILE)
#     placeholders = ",".join(["?"] * len(receipt_ids))
#     df = pd.read_sql_query(f"SELECT * FROM receipts WHERE id IN ({placeholders})", conn, params=receipt_ids)
#     conn.close()
#     return df

# # ---------------- Matching Logic ---------------- #
# def compare_fields(bank, receipt):
#     def status(b, r, label):
#         if not b or not r:
#             return "⚠️ Missing"
#         if label == "Amount":
#             try:
#                 b_val = round(float(str(b).replace(',', '.')), 2)
#                 r_val = round(float(str(r).replace(',', '.')), 2)
#                 return "✅" if b_val == r_val else "❌"
#             except:
#                 return "❌"
#         elif label == "Date":
#             try:
#                 b_date = pd.to_datetime(b, dayfirst=True)
#                 r_date = pd.to_datetime(r, dayfirst=True)
#                 return "✅" if b_date == r_date else "❌"
#             except:
#                 return "⚠️"
#         elif label == "Merchant Name":
#             return "✅" if b.lower() == r.lower() else "⚠️ Slight mismatch"
#         else:
#             return "✅" if str(b).strip().lower() == str(r).strip().lower() else "❌"

#     return [
#         ["Merchant Name", bank["merchant_name"], receipt.get("merchant_name", "Missing"), status(bank["merchant_name"], receipt.get("merchant_name", ""), "Merchant Name")],
#         ["Amount", str(bank["bank_amount"]), str(receipt.get("amount", "Missing")), status(bank["bank_amount"], receipt.get("amount", ""), "Amount")],
#         ["Date", bank["bank_date"], receipt.get("date", "Missing"), status(bank["bank_date"], receipt.get("date", ""), "Date")],
#         ["Time", bank.get("bank_time", "—"), receipt.get("time", "Missing"), "⚠️ Time not in bank"],
#         ["Currency", bank["currency"], receipt.get("currency", "Missing"), status(bank["currency"], receipt.get("currency", ""), "Currency")],
#         ["Payment Method", bank["payment_method"], receipt.get("payment_method", "Missing"), status(bank["payment_method"], receipt.get("payment_method", ""), "Payment Method")]
#     ]

# # ---------------- Save Logic ---------------- #
# def submit_to_auditor(report_id, best_fields, best_receipt_name):
#     if best_fields is None or best_fields.empty or not best_receipt_name:
#         return "❌ No best match to submit."

#     conn = sqlite3.connect(DB_FILE)
#     cursor = conn.cursor()

#     cursor.execute("""
#         INSERT INTO matched_reports (
#             report_id, matched_name, bank_date, bank_amount, currency,
#             payment_method, merchant_name, receipt_date, receipt_amount,
#             receipt_name, review_status, auditor_comment
#         ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
#     """, (
#         report_id,
#         best_receipt_name,
#         best_fields.iloc[2,1],
#         float(str(best_fields.iloc[1,1]).replace(',', '.')),
#         best_fields.iloc[4,1],
#         best_fields.iloc[5,1],
#         best_fields.iloc[0,1],
#         best_fields.iloc[2,2],
#         float(str(best_fields.iloc[1,2]).replace(',', '.')),
#         best_fields.iloc[0,2],
#         "",
#         ""
#     ))

#     cursor.execute("UPDATE reports SET status = 'Submitted for Audit' WHERE id = ?", (report_id,))
#     conn.commit()
#     conn.close()

#     return "📤 Best matched receipt submitted to Auditor."

# # ---------------- Gradio UI ---------------- #
# def accountant_tab():
#     with gr.Blocks() as tab:
#         gr.Markdown("## 🧾 Bank Statement Matching (Field Comparison)")

#         with gr.Row():
#             report_dropdown = gr.Dropdown(label="Select Report to Match", choices=[])
#             refresh_btn = gr.Button("🔄 Refresh Reports")

#         statement_pdf = gr.File(label="Upload Bank Statement PDF", file_types=[".pdf"])
#         match_btn = gr.Button("⚖️ Match Expenses")

#         match_table = gr.Dataframe(headers=["Category", "Matching Receipt", "Comments"], datatype=["str"] * 3, interactive=False)
#         field_table = gr.Dataframe(headers=["Statement Row", "Field", "Bank Statement", "Receipt", "Match Status"], datatype=["str"] * 5, interactive=False)
#         best_match_text = gr.Textbox(label="Best Matched Receipt Summary", interactive=False)
#         best_field_table = gr.Dataframe(headers=["Field", "Bank Statement", "Receipt", "Match Status"], datatype=["str"] * 4, interactive=False)

#         notes = gr.Textbox(label="Submission Status")

#         submit_btn = gr.Button("📤 Submit to Auditor")

#         with gr.Column():
#             gr.Markdown("### 📥 Report Submission to Auditor")
#             report_table = gr.Dataframe(headers=["Id", "Report", "Status"], interactive=False)
#             refresh_reports = gr.Button("🔄 Refresh Submitted Reports")

#         def refresh_report_list():
#             df = load_reports()
#             return gr.update(choices=[f"{row['id']} - {row['report_name']}" for _, row in df.iterrows()])

#         def match_expenses(report_label, uploaded_pdf):
#             if not report_label or not uploaded_pdf:
#                 return [], [], "Please select a report and upload a PDF.", "", []

#             report_id = int(report_label.split(" - ")[0])
#             df = load_reports()
#             report_row = df[df['id'] == report_id].iloc[0]
#             receipt_ids = [int(x.strip()) for x in report_row["receipt_ids"].split(",") if x.strip().isdigit()]
#             receipts_df = load_receipts(receipt_ids)
#             statement_df = extract_statement_data(uploaded_pdf)

#             all_match_rows = []
#             full_field_table = []
#             used_receipt_ids = set()

#             best_overall_score = -1
#             best_match_fields = []
#             best_match_receipt_name = ""

#             for i, stmt in statement_df.iterrows():
#                 amount_matches = receipts_df[receipts_df["amount"].apply(lambda x: round(float(str(x).replace(',', '.')), 2)) == round(stmt["bank_amount"], 2)]
#                 if amount_matches.empty:
#                     match_info = "❌ No match found"
#                     comment = "Please verify manually"
#                     dummy = {"merchant_name": "—", "amount": "—", "date": "—", "time": "—", "currency": "—", "payment_method": "—"}
#                     fields = compare_fields(stmt, dummy)
#                     all_match_rows.append(["no match", match_info, comment])
#                     for row in fields:
#                         full_field_table.append([f"Row {i} - —"] + row)
#                     continue

#                 r = amount_matches.iloc[0]
#                 fields = compare_fields(stmt, r)
#                 used_receipt_ids.add(r["id"])
#                 match_info = f"✅ Matched: {r['receipt_name']} (Row {i})"
#                 comment = r.get('merchant_name', '')
#                 all_match_rows.append(["match", match_info, comment])
#                 for row in fields:
#                     full_field_table.append([f"Row {i} - {r.get('receipt_name', '—')}"] + row)

#                 best_score = sum(1 for _, _, _, s in fields if s == "✅")
#                 if best_score > best_overall_score:
#                     best_overall_score = best_score
#                     best_match_fields = fields
#                     best_match_receipt_name = f"Best Matched Receipt: {r['receipt_name']} (Statement Row {i})"

#             return all_match_rows, full_field_table, best_match_receipt_name, best_match_receipt_name, best_match_fields

#         def submit_handler(report_label, best_fields, best_receipt_name):
#             if not report_label:
#                 return "No report selected."
#             report_id = int(report_label.split(" - ")[0])
#             return submit_to_auditor(report_id, best_fields, best_receipt_name)

#         def reload_report_table():
#             df = load_reports()
#             return [[row["id"], row["report_name"], row["status"]] for _, row in df.iterrows()]

#         refresh_btn.click(fn=refresh_report_list, outputs=report_dropdown)
#         match_btn.click(fn=match_expenses, inputs=[report_dropdown, statement_pdf], outputs=[match_table, field_table, best_match_text, notes, best_field_table])
#         submit_btn.click(fn=submit_handler, inputs=[report_dropdown, best_field_table, best_match_text], outputs=notes)
#         refresh_reports.click(fn=reload_report_table, outputs=report_table)

#     return tab

# if __name__ == "__main__":
#     accountant_tab().launch()

# import gradio as gr
# import sqlite3
# import pandas as pd
# import fitz  # PyMuPDF
# import re

# DB_FILE = "receipts.db"

# # ---------------- PDF Extraction ---------------- #
# def extract_statement_data(pdf_file):
#     doc = fitz.open(pdf_file.name)
#     text = ""
#     for page in doc:
#         text += page.get_text()
#     text = re.sub(r'\n+', '\n', text)
#     text = re.sub(r'(?<=\d)\s+(?=\d)', '', text)

#     pattern = re.compile(r"(\d{2}-\d{2}-\d{4}).*?EUR.*?(\d{1,3}(?:[.,]\d{2}))", re.DOTALL)
#     rows = []
#     for match in pattern.findall(text):
#         date, amount = match
#         amount = amount.replace(',', '.')
#         rows.append({
#             "bank_date": date.strip(),
#             "bank_amount": float(amount),
#             "currency": "EUR",
#             "merchant_name": "MACOLA RESTORAN LINIJA",
#             "payment_method": "Visa",
#             "bank_time": ""
#         })
#     return pd.DataFrame(rows)

# # ---------------- Load Data ---------------- #
# def load_reports():
#     conn = sqlite3.connect(DB_FILE)
#     df = pd.read_sql_query("SELECT id, report_name, status, receipt_ids FROM reports", conn)
#     conn.close()
#     return df

# def load_receipts(receipt_ids):
#     conn = sqlite3.connect(DB_FILE)
#     placeholders = ",".join(["?"] * len(receipt_ids))
#     df = pd.read_sql_query(f"SELECT * FROM receipts WHERE id IN ({placeholders})", conn, params=receipt_ids)
#     conn.close()
#     return df

# # ---------------- Matching Logic ---------------- #
# def compare_fields(bank, receipt):
#     def status(b, r, label):
#         if not b or not r or str(b).strip() in ["—", "Missing"] or str(r).strip() in ["—", "Missing"]:
#             return "❌"
#         if label == "Amount":
#             try:
#                 b_val = round(float(str(b).replace(',', '.')), 2)
#                 r_val = round(float(str(r).replace(',', '.')), 2)
#                 return "✅" if b_val == r_val else "❌"
#             except:
#                 return "❌"
#         elif label == "Date":
#             try:
#                 b_date = pd.to_datetime(b, dayfirst=True)
#                 r_date = pd.to_datetime(r, dayfirst=True)
#                 return "✅" if b_date == r_date else "❌"
#             except:
#                 return "⚠️"
#         elif label == "Merchant Name":
#             return "✅" if b.lower() == r.lower() else "⚠️ Slight mismatch"
#         else:
#             return "✅" if str(b).strip().lower() == str(r).strip().lower() else "❌"

#     return [
#         ["Merchant Name", bank["merchant_name"], receipt.get("merchant_name", "Missing"), status(bank["merchant_name"], receipt.get("merchant_name", ""), "Merchant Name")],
#         ["Amount", str(bank["bank_amount"]), str(receipt.get("amount", "Missing")), status(bank["bank_amount"], receipt.get("amount", ""), "Amount")],
#         ["Date", bank["bank_date"], receipt.get("date", "Missing"), status(bank["bank_date"], receipt.get("date", ""), "Date")],
#         ["Time", bank.get("bank_time", "—"), receipt.get("time", "—"), status(bank.get("bank_time", "—"), receipt.get("time", "—"), "Time")],
#         ["Currency", bank["currency"], receipt.get("currency", "Missing"), status(bank["currency"], receipt.get("currency", ""), "Currency")],
#         ["Payment Method", bank["payment_method"], receipt.get("payment_method", "Missing"), status(bank["payment_method"], receipt.get("payment_method", ""), "Payment Method")]
#     ]

# # ---------------- Save Logic ---------------- #
# def submit_all_matches(report_id, match_records):
#     if not match_records:
#         return "❌ No matched receipts to submit."

#     conn = sqlite3.connect(DB_FILE)
#     cursor = conn.cursor()

#     for rec in match_records:
#         fields = rec["fields"]
#         receipt_name = rec["receipt_name"]
#         cursor.execute("""
#             INSERT INTO matched_reports (
#             report_id, matched_name, bank_date, bank_amount, currency,
#             payment_method, merchant_name, receipt_date, receipt_amount,
#             receipt_name, review_status, auditor_comment, status
#         ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
#         """, (
#             report_id,
#             receipt_name,
#             fields[2][1],
#             float(str(fields[1][1]).replace(',', '.')),
#             fields[4][1],
#             fields[5][1],
#             fields[0][1],
#             fields[2][2],
#             float(str(fields[1][2]).replace(',', '.')),
#             fields[0][2],
#             "",
#             "",
#             "Submitted for Audit"  # ✅ this ensures auditor sees it
#         ))

#     cursor.execute("UPDATE reports SET status = 'Submitted for Audit' WHERE id = ?", (report_id,))
#     conn.commit()
#     conn.close()

#     return f"📤 {len(match_records)} matched receipts submitted to Auditor."

# # ---------------- Gradio UI ---------------- #
# def accountant_tab():
#     with gr.Blocks() as tab:
#         gr.Markdown("## 🧾 Bank Statement Matching (Field Comparison)")

#         with gr.Row():
#             report_dropdown = gr.Dropdown(label="Select Report to Match", choices=[])
#             refresh_btn = gr.Button("🔄 Refresh Reports")

#         statement_pdf = gr.File(label="Upload Bank Statement PDF", file_types=[".pdf"])
#         match_btn = gr.Button("⚖️ Match Expenses")

#         match_table = gr.Dataframe(headers=["Category", "Matching Receipt", "Comments"], datatype=["str"] * 3, interactive=False)
#         field_table = gr.Dataframe(headers=["Statement Row", "Field", "Bank Statement", "Receipt", "Match Status"], datatype=["str"] * 5, interactive=False)
#         notes = gr.Textbox(label="Submission Status")
#         submit_btn = gr.Button("📤 Submit to Auditor")

#         with gr.Column():
#             gr.Markdown("### 📥 Report Submission to Auditor")
#             report_table = gr.Dataframe(headers=["Id", "Report", "Status"], interactive=False)
#             refresh_reports = gr.Button("🔄 Refresh Submitted Reports")

#         matched_cache = []

#         def refresh_report_list():
#             df = load_reports()
#             return gr.update(choices=[f"{row['id']} - {row['report_name']}" for _, row in df.iterrows()])

#         def match_expenses(report_label, uploaded_pdf):
#             nonlocal matched_cache
#             if not report_label or not uploaded_pdf:
#                 return [], [], "Please select a report and upload a PDF."

#             report_id = int(report_label.split(" - ")[0])
#             df = load_reports()
#             report_row = df[df['id'] == report_id].iloc[0]
#             receipt_ids = [int(x.strip()) for x in report_row["receipt_ids"].split(",") if x.strip().isdigit()]
#             receipts_df = load_receipts(receipt_ids)
#             statement_df = extract_statement_data(uploaded_pdf)

#             all_match_rows = []
#             full_field_table = []
#             matched_cache = []

#             for i, stmt in statement_df.iterrows():
#                 amount_matches = receipts_df[receipts_df["amount"].apply(lambda x: round(float(str(x).replace(',', '.')), 2)) == round(stmt["bank_amount"], 2)]
#                 if amount_matches.empty:
#                     all_match_rows.append(["no match", "❌ No match found", "Please verify manually"])
#                     dummy = {"merchant_name": "—", "amount": "—", "date": "—", "time": "—", "currency": "—", "payment_method": "—"}
#                     fields = compare_fields(stmt, dummy)
#                     for row in fields:
#                         full_field_table.append([f"Row {i} - —"] + row)
#                     continue

#                 r = amount_matches.iloc[0]
#                 fields = compare_fields(stmt, r)
#                 match_info = f"✅ Matched: {r['receipt_name']} (Row {i})"
#                 comment = r.get('merchant_name', '')
#                 all_match_rows.append(["match", match_info, comment])
#                 for row in fields:
#                     full_field_table.append([f"Row {i} - {r.get('receipt_name', '—')}"] + row)

#                 matched_cache.append({
#                     "fields": fields,
#                     "receipt_name": r['receipt_name']
#                 })

#             return all_match_rows, full_field_table, "Matching completed. Click Submit to finalize."

#         def submit_handler(report_label):
#             if not report_label:
#                 return "❌ No report selected."
#             report_id = int(report_label.split(" - ")[0])
#             return submit_all_matches(report_id, matched_cache)

#         def reload_report_table():
#             df = load_reports()
#             return [[row["id"], row["report_name"], row["status"]] for _, row in df.iterrows()]

#         refresh_btn.click(fn=refresh_report_list, outputs=report_dropdown)
#         match_btn.click(fn=match_expenses, inputs=[report_dropdown, statement_pdf], outputs=[match_table, field_table, notes])
#         submit_btn.click(fn=submit_handler, inputs=[report_dropdown], outputs=notes)
#         refresh_reports.click(fn=reload_report_table, outputs=report_table)

#     return tab

# if __name__ == "__main__":
#     accountant_tab().launch()

# import gradio as gr
# import sqlite3
# import pandas as pd
# import fitz  # PyMuPDF
# import re
# import os

# DB_FILE = "receipts.db"

# # ---------------- PDF Extraction ---------------- #
# def extract_statement_data(pdf_file):
#     doc = fitz.open(pdf_file.name)
#     text = ""
#     for page in doc:
#         text += page.get_text()
#     text = re.sub(r'\n+', '\n', text)
#     text = re.sub(r'(?<=\d)\s+(?=\d)', '', text)

#     pattern = re.compile(r"(\d{2}-\d{2}-\d{4}).*?EUR.*?(\d{1,3}(?:[.,]\d{2}))", re.DOTALL)
#     rows = []
#     for match in pattern.findall(text):
#         date, amount = match
#         amount = amount.replace(',', '.')
#         rows.append({
#             "bank_date": date.strip(),
#             "bank_amount": float(amount),
#             "currency": "EUR",
#             "merchant_name": "MACOLA RESTORAN LINIJA",
#             "payment_method": "Visa",
#             "bank_time": ""
#         })
#     return pd.DataFrame(rows)

# # ---------------- Load Data ---------------- #
# def load_reports():
#     conn = sqlite3.connect(DB_FILE)
#     df = pd.read_sql_query("SELECT id, report_name, status, receipt_ids FROM reports", conn)
#     conn.close()
#     return df

# def load_receipts(receipt_ids):
#     conn = sqlite3.connect(DB_FILE)
#     placeholders = ",".join(["?"] * len(receipt_ids))
#     df = pd.read_sql_query(f"SELECT * FROM receipts WHERE id IN ({placeholders})", conn, params=receipt_ids)
#     conn.close()
#     return df

# # ---------------- Matching Logic ---------------- #
# def compare_fields(bank, receipt):
#     def status(b, r, label):
#         if not b or not r or str(b).strip() in ["—", "Missing"] or str(r).strip() in ["—", "Missing"]:
#             return "❌"
#         if label == "Amount":
#             try:
#                 b_val = round(float(str(b).replace(',', '.')), 2)
#                 r_val = round(float(str(r).replace(',', '.')), 2)
#                 return "✅" if b_val == r_val else "❌"
#             except:
#                 return "❌"
#         elif label == "Date":
#             try:
#                 b_date = pd.to_datetime(b, dayfirst=True)
#                 r_date = pd.to_datetime(r, dayfirst=True)
#                 return "✅" if b_date == r_date else "❌"
#             except:
#                 return "⚠️"
#         elif label == "Merchant Name":
#             return "✅" if b.lower() == r.lower() else "⚠️ Slight mismatch"
#         else:
#             return "✅" if str(b).strip().lower() == str(r).strip().lower() else "❌"

#     return [
#         ["Merchant Name", bank["merchant_name"], receipt.get("merchant_name", "Missing"), status(bank["merchant_name"], receipt.get("merchant_name", ""), "Merchant Name")],
#         ["Amount", str(bank["bank_amount"]), str(receipt.get("amount", "Missing")), status(bank["bank_amount"], receipt.get("amount", ""), "Amount")],
#         ["Date", bank["bank_date"], receipt.get("date", "Missing"), status(bank["bank_date"], receipt.get("date", ""), "Date")],
#         ["Time", bank.get("bank_time", "—"), receipt.get("time", "—"), status(bank.get("bank_time", "—"), receipt.get("time", "—"), "Time")],
#         ["Currency", bank["currency"], receipt.get("currency", "Missing"), status(bank["currency"], receipt.get("currency", ""), "Currency")],
#         ["Payment Method", bank["payment_method"], receipt.get("payment_method", "Missing"), status(bank["payment_method"], receipt.get("payment_method", ""), "Payment Method")]
#     ]

# # ---------------- Save Logic ---------------- #
# def submit_all_matches(report_id, match_records):
#     if not match_records:
#         return "❌ No matched receipts to submit."

#     conn = sqlite3.connect(DB_FILE)
#     cursor = conn.cursor()

#     for rec in match_records:
#         fields = rec["fields"]
#         receipt_name = rec["receipt_name"]
#         cursor.execute("""
#             INSERT INTO matched_reports (
#             report_id, matched_name, bank_date, bank_amount, currency,
#             payment_method, merchant_name, receipt_date, receipt_amount,
#             receipt_name, review_status, auditor_comment, status
#         ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
#         """, (
#             report_id,
#             receipt_name,
#             fields[2][1],
#             float(str(fields[1][1]).replace(',', '.')),
#             fields[4][1],
#             fields[5][1],
#             fields[0][1],
#             fields[2][2],
#             float(str(fields[1][2]).replace(',', '.')),
#             fields[0][2],
#             "",
#             "",
#             "Submitted for Audit"
#         ))

#     cursor.execute("UPDATE reports SET status = 'Submitted for Audit' WHERE id = ?", (report_id,))
#     conn.commit()
#     conn.close()

#     return f"📤 {len(match_records)} matched receipts submitted to Auditor."

# # ---------------- Rejected Review Tab ---------------- #
# def load_rejected_lines(report_id):
#     conn = sqlite3.connect(DB_FILE)
#     df = pd.read_sql_query("""
#         SELECT id, receipt_name, merchant_name, bank_amount, bank_date, auditor_comment 
#         FROM matched_reports 
#         WHERE report_id = ? AND LOWER(status) != 'approved'
#     """, conn, params=(report_id,))
#     conn.close()

#     if df.empty:
#         return []

#     # Build display rows
#     rows = []
#     for i, row in df.iterrows():
#         receipt_link = row['receipt_name'] if row['receipt_name'] else "-"
#         supporting_doc = f"{row['merchant_name']} | {row['bank_amount']} EUR | {row['bank_date']}"
#         comment = row['auditor_comment'] if row['auditor_comment'] else "-"
#         rows.append([f"Line {i+1}", receipt_link, supporting_doc, comment])

#     return rows

# def rejected_review_tab():
#     with gr.TabItem("🔁 Rejected Reports Review"):
#         with gr.Row():
#             rejected_dropdown = gr.Dropdown(label="Select Rejected Report", choices=[])
#             refresh_rejected_btn = gr.Button("🔄 Refresh List")
            
#         rejected_table = gr.HTML(label="Rejected Lines")
#         resubmit_btn = gr.Button("📤 Resubmit to Auditor")
#         status_text = gr.Textbox(label="Status", interactive=False)

#         def get_rejected_reports():
#             conn = sqlite3.connect(DB_FILE)
#             df = pd.read_sql_query("""
#                 SELECT DISTINCT report_id 
#                 FROM matched_reports 
#                 WHERE LOWER(TRIM(status)) != 'approved'
#             """, conn)
#             conn.close()
            
#             if df.empty:
#                 print("Rejected Reports Found: NONE")
#                 return gr.update(choices=[], value=None)
            
#             print("Rejected Reports Found:", df)
#             choices = [str(rid) for rid in df['report_id'].unique()]
#             return gr.update(choices=choices, value=choices[0])
        
#         def load_rejected_lines(report_id):
#             conn = sqlite3.connect(DB_FILE)
#             df = pd.read_sql_query("""
#                 SELECT rowid, receipt_name, matched_name, bank_date, bank_amount, currency, 
#                         payment_method, merchant_name, receipt_date, receipt_amount, auditor_comment
#                 FROM matched_reports
#                 WHERE report_id = ? AND LOWER(status) != 'approved'
#             """, conn, params=(report_id,))
#             conn.close()
            
#             if df.empty:
#                 return "<p>No rejected lines found for this report.</p>"
            
#             html = "<table border='1' style='border-collapse:collapse; width:100%'>"
#             html += "<tr><th>Line</th><th>Receipt Link</th><th>Supporting Doc</th><th>Auditor Comment</th></tr>"
            
#             for idx, row in df.iterrows():
#                 filename = row['receipt_name']
#                 if filename:
#                     receipt_link = filename if filename else "—"
#                 else:
#                     receipt_link = "—"
                
#                 supporting = f"{row['merchant_name']} | {row['bank_amount']} {row['currency']}" if row['merchant_name'] else "—"
#                 comment = row['auditor_comment'] or "—"
                
#                 html += f"<tr><td>Line {idx+1}</td><td>{receipt_link}</td><td>{supporting}</td><td>{comment}</td></tr>"
                
#             html += "</table>"
#             return html
    
#         def resubmit_report(report_id):
#             conn = sqlite3.connect(DB_FILE)
#             cursor = conn.cursor()

#             # Update matched_reports and reports tables
#             cursor.execute("""
#                 UPDATE matched_reports 
#                 SET status = 'Re-submitted', auditor_comment = ''
#                 WHERE report_id = ? AND LOWER(status) != 'approved'
#             """, (report_id,))

#             cursor.execute("""
#                 UPDATE reports 
#                 SET status = 'Re-submitted'
#                 WHERE id = ?
#             """, (report_id,))
#             conn.commit()
#             conn.close()
#             return f"✅ Report {report_id} resubmitted to Auditor."

#         # Button and Dropdown triggers
#         refresh_rejected_btn.click(fn=get_rejected_reports, outputs=rejected_dropdown)
#         rejected_dropdown.change(fn=load_rejected_lines, inputs=rejected_dropdown, outputs=rejected_table)
#         resubmit_btn.click(fn=resubmit_report, inputs=rejected_dropdown, outputs=status_text)

# # ---------------- Gradio UI ---------------- #
# def accountant_tab():
#     with gr.Blocks() as tab:
#         gr.Markdown("## 🧾 Bank Statement Matching (Field Comparison)")

#         with gr.Row():
#             report_dropdown = gr.Dropdown(label="Select Report to Match", choices=[])
#             refresh_btn = gr.Button("🔄 Refresh Reports")

#         statement_pdf = gr.File(label="Upload Bank Statement PDF", file_types=[".pdf"])
#         match_btn = gr.Button("⚖️ Match Expenses")

#         match_table = gr.Dataframe(headers=["Category", "Matching Receipt", "Comments"], datatype=["str"] * 3, interactive=False)
#         field_table = gr.Dataframe(headers=["Statement Row", "Field", "Bank Statement", "Receipt", "Match Status"], datatype=["str"] * 5, interactive=False)
#         notes = gr.Textbox(label="Submission Status")
#         submit_btn = gr.Button("📤 Submit to Auditor")

#         with gr.Column():
#             gr.Markdown("### 📥 Report Submission to Auditor")
#             report_table = gr.Dataframe(headers=["Id", "Report", "Status"], interactive=False)
#             refresh_reports = gr.Button("🔄 Refresh Submitted Reports")

#         matched_cache = []

#         def refresh_report_list():
#             df = load_reports()
#             return gr.update(choices=[f"{row['id']} - {row['report_name']}" for _, row in df.iterrows()])

#         def match_expenses(report_label, uploaded_pdf):
#             nonlocal matched_cache
#             if not report_label or not uploaded_pdf:
#                 return [], [], "Please select a report and upload a PDF."

#             report_id = int(report_label.split(" - ")[0])
#             df = load_reports()
#             report_row = df[df['id'] == report_id].iloc[0]
#             receipt_ids = [int(x.strip()) for x in report_row["receipt_ids"].split(",") if x.strip().isdigit()]
#             receipts_df = load_receipts(receipt_ids)
#             statement_df = extract_statement_data(uploaded_pdf)

#             all_match_rows = []
#             full_field_table = []
#             matched_cache = []

#             for i, stmt in statement_df.iterrows():
#                 amount_matches = receipts_df[receipts_df["amount"].apply(lambda x: round(float(str(x).replace(',', '.')), 2)) == round(stmt["bank_amount"], 2)]
#                 if amount_matches.empty:
#                     all_match_rows.append(["no match", "❌ No match found", "Please verify manually"])
#                     dummy = {"merchant_name": "—", "amount": "—", "date": "—", "time": "—", "currency": "—", "payment_method": "—"}
#                     fields = compare_fields(stmt, dummy)
#                     for row in fields:
#                         full_field_table.append([f"Row {i} - —"] + row)
#                     continue

#                 r = amount_matches.iloc[0]
#                 fields = compare_fields(stmt, r)
#                 match_info = f"✅ Matched: {r['receipt_name']} (Row {i})"
#                 comment = r.get('merchant_name', '')
#                 all_match_rows.append(["match", match_info, comment])
#                 for row in fields:
#                     full_field_table.append([f"Row {i} - {r.get('receipt_name', '—')}"] + row)

#                 matched_cache.append({
#                     "fields": fields,
#                     "receipt_name": r['receipt_name']
#                 })

#             return all_match_rows, full_field_table, "Matching completed. Click Submit to finalize."

#         def submit_handler(report_label):
#             if not report_label:
#                 return "❌ No report selected."
#             report_id = int(report_label.split(" - ")[0])
#             return submit_all_matches(report_id, matched_cache)

#         def reload_report_table():
#             df = load_reports()
#             return [[row["id"], row["report_name"], row["status"]] for _, row in df.iterrows()]

#         refresh_btn.click(fn=refresh_report_list, outputs=report_dropdown)
#         match_btn.click(fn=match_expenses, inputs=[report_dropdown, statement_pdf], outputs=[match_table, field_table, notes])
#         submit_btn.click(fn=submit_handler, inputs=[report_dropdown], outputs=notes)
#         refresh_reports.click(fn=reload_report_table, outputs=report_table)

#         rejected_review_tab()

#     return tab

# import gradio as gr
# import sqlite3
# import pandas as pd
# import fitz  # PyMuPDF
# import re
# import os

# DB_FILE = "receipts.db"

# # ------------- PDF Extraction ------------- #
# def extract_statement_data(pdf_file):
#     doc = fitz.open(pdf_file.name)
#     text = ""
#     for page in doc:
#         text += page.get_text()
#     text = re.sub(r'\n+', '\n', text)
#     text = re.sub(r'(?<=\d)\s+(?=\d)', '', text)

#     pattern = re.compile(r"(\d{2}-\d{2}-\d{4}).*?EUR.*?(\d{1,3}(?:[.,]\d{2}))", re.DOTALL)
#     rows = []
#     for match in pattern.findall(text):
#         date, amount = match
#         amount = amount.replace(',', '.')
#         rows.append({
#             "bank_date": date.strip(),
#             "bank_amount": float(amount),
#             "currency": "EUR",
#             "merchant_name": "MACOLA RESTORAN LINIJA",
#             "payment_method": "Visa",
#             "bank_time": ""
#         })
#     return pd.DataFrame(rows)

# # ------------- Utility Loaders ------------- #
# def load_reports():
#     conn = sqlite3.connect(DB_FILE)
#     df = pd.read_sql_query("SELECT id, report_name, status, receipt_ids FROM reports", conn)
#     conn.close()
#     return df

# def load_receipts(receipt_ids):
#     conn = sqlite3.connect(DB_FILE)
#     placeholders = ",".join(["?"] * len(receipt_ids))
#     df = pd.read_sql_query(f"SELECT * FROM receipts WHERE id IN ({placeholders})", conn, params=receipt_ids)
#     conn.close()
#     return df

# # ------------- Matching Logic ------------- #
# def compare_fields(bank, receipt):
#     def status(b, r, label):
#         if not b or not r or str(b).strip() in ["—", "Missing"] or str(r).strip() in ["—", "Missing"]:
#             return "❌"
#         if label == "Amount":
#             try:
#                 b_val = round(float(str(b).replace(',', '.')), 2)
#                 r_val = round(float(str(r).replace(',', '.')), 2)
#                 return "✅" if b_val == r_val else "❌"
#             except:
#                 return "❌"
#         elif label == "Date":
#             try:
#                 b_date = pd.to_datetime(b, dayfirst=True)
#                 r_date = pd.to_datetime(r, dayfirst=True)
#                 return "✅" if b_date == r_date else "❌"
#             except:
#                 return "⚠️"
#         elif label == "Merchant Name":
#             return "✅" if b.lower() == r.lower() else "⚠️ Slight mismatch"
#         else:
#             return "✅" if str(b).strip().lower() == str(r).strip().lower() else "❌"

#     return [
#         ["Merchant Name", bank["merchant_name"], receipt.get("merchant_name", "Missing"), status(bank["merchant_name"], receipt.get("merchant_name", ""), "Merchant Name")],
#         ["Amount", str(bank["bank_amount"]), str(receipt.get("amount", "Missing")), status(bank["bank_amount"], receipt.get("amount", ""), "Amount")],
#         ["Date", bank["bank_date"], receipt.get("date", "Missing"), status(bank["bank_date"], receipt.get("date", ""), "Date")],
#         ["Time", bank.get("bank_time", "—"), receipt.get("time", "—"), status(bank.get("bank_time", "—"), receipt.get("time", "—"), "Time")],
#         ["Currency", bank["currency"], receipt.get("currency", "Missing"), status(bank["currency"], receipt.get("currency", ""), "Currency")],
#         ["Payment Method", bank["payment_method"], receipt.get("payment_method", "Missing"), status(bank["payment_method"], receipt.get("payment_method", ""), "Payment Method")]
#     ]

# # ------------- Submit Logic ------------- #
# def submit_all_matches(report_id, match_records):
#     if not match_records:
#         return "❌ No matched receipts to submit."

#     conn = sqlite3.connect(DB_FILE)
#     cursor = conn.cursor()

#     for rec in match_records:
#         fields = rec["fields"]
#         receipt_name = rec["receipt_name"]
#         cursor.execute("""
#             INSERT INTO matched_reports (
#             report_id, matched_name, bank_date, bank_amount, currency,
#             payment_method, merchant_name, receipt_date, receipt_amount,
#             receipt_name, review_status, auditor_comment, status
#         ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
#         """, (
#             report_id,
#             receipt_name,
#             fields[2][1],
#             float(str(fields[1][1]).replace(',', '.')),
#             fields[4][1],
#             fields[5][1],
#             fields[0][1],
#             fields[2][2],
#             float(str(fields[1][2]).replace(',', '.')),
#             fields[0][2],
#             "",
#             "",
#             "Submitted for Audit"
#         ))

#     cursor.execute("UPDATE reports SET status = 'Submitted for Audit' WHERE id = ?", (report_id,))
#     conn.commit()
#     conn.close()

#     return f"📤 {len(match_records)} matched receipts submitted to Auditor."

# # ------------- Rejected Review Section ------------- #
# def rejected_review_tab():
#     with gr.TabItem("🔁 Rejected Reports Review"):
#         with gr.Row():
#             rejected_dropdown = gr.Dropdown(label="Select Rejected Report", choices=[])
#             refresh_rejected_btn = gr.Button("🔄 Refresh List")

#         edit_table = gr.Dataframe(headers=["Line", "Merchant", "Amount", "Date", "Currency", "Payment Method", "Auditor Comment"], interactive=True)
#         save_btn = gr.Button("💾 Save Edits")
#         resubmit_btn = gr.Button("📤 Resubmit to Auditor")
#         status_text = gr.Textbox(label="Status", interactive=False)

#         def get_rejected_reports():
#             conn = sqlite3.connect(DB_FILE)
#             df = pd.read_sql_query("""
#                 SELECT DISTINCT report_id 
#                 FROM matched_reports 
#                 WHERE LOWER(TRIM(status)) != 'approved'
#             """, conn)
#             conn.close()

#             choices = [str(rid) for rid in df['report_id'].unique()]
#             return gr.update(choices=choices, value=choices[0] if choices else None)

#         def load_editable_table(report_id):
#             conn = sqlite3.connect(DB_FILE)
#             df = pd.read_sql_query("""
#                 SELECT rowid, merchant_name, bank_amount, bank_date, currency, payment_method, auditor_comment
#                 FROM matched_reports
#                 WHERE report_id = ? AND LOWER(status) != 'approved'
#             """, conn, params=(report_id,))
#             conn.close()

#             if df.empty:
#                 return []

#             df.insert(0, "Line", [f"Line {i+1}" for i in range(len(df))])
#             return df.values.tolist()

#         def save_edits(report_id, edited_rows):
#             conn = sqlite3.connect(DB_FILE)
#             cursor = conn.cursor()

#             for i, row in enumerate(edited_rows):
#                 merchant, amount, date, currency, method = row[1], row[2], row[3], row[4], row[5]
#                 cursor.execute("""
#                     UPDATE matched_reports 
#                     SET merchant_name = ?, bank_amount = ?, bank_date = ?, currency = ?, payment_method = ?
#                     WHERE report_id = ? AND rowid = (
#                         SELECT rowid FROM matched_reports 
#                         WHERE report_id = ? AND LOWER(status) != 'approved'
#                         LIMIT 1 OFFSET ?
#                     )
#                 """, (merchant, amount, date, currency, method, report_id, report_id, i))

#             conn.commit()
#             conn.close()
#             return "✅ Edits saved."

#         def resubmit_report(report_id):
#             conn = sqlite3.connect(DB_FILE)
#             cursor = conn.cursor()
#             cursor.execute("""
#                 UPDATE matched_reports 
#                 SET status = 'Re-submitted', auditor_comment = ''
#                 WHERE report_id = ? AND LOWER(status) != 'approved'
#             """, (report_id,))
#             cursor.execute("UPDATE reports SET status = 'Re-submitted' WHERE id = ?", (report_id,))
#             conn.commit()
#             conn.close()
#             return f"✅ Report {report_id} resubmitted to Auditor."

#         refresh_rejected_btn.click(fn=get_rejected_reports, outputs=rejected_dropdown)
#         rejected_dropdown.change(fn=load_editable_table, inputs=rejected_dropdown, outputs=edit_table)
#         save_btn.click(fn=save_edits, inputs=[rejected_dropdown, edit_table], outputs=status_text)
#         resubmit_btn.click(fn=resubmit_report, inputs=rejected_dropdown, outputs=status_text)

# # ------------- Main Accountant Tab ------------- #
# def accountant_tab():
#     with gr.Blocks() as tab:
#         gr.Markdown("## 🧾 Bank Statement Matching (Field Comparison)")

#         with gr.Row():
#             report_dropdown = gr.Dropdown(label="Select Report to Match", choices=[])
#             refresh_btn = gr.Button("🔄 Refresh Reports")

#         statement_pdf = gr.File(label="Upload Bank Statement PDF", file_types=[".pdf"])
#         match_btn = gr.Button("⚖️ Match Expenses")

#         match_table = gr.Dataframe(headers=["Category", "Matching Receipt", "Comments"], datatype=["str"] * 3, interactive=False)
#         field_table = gr.Dataframe(headers=["Statement Row", "Field", "Bank Statement", "Receipt", "Match Status"], datatype=["str"] * 5, interactive=False)
#         notes = gr.Textbox(label="Submission Status")
#         submit_btn = gr.Button("📤 Submit to Auditor")

#         with gr.Column():
#             gr.Markdown("### 📥 Report Submission to Auditor")
#             report_table = gr.Dataframe(headers=["Id", "Report", "Status"], interactive=False)
#             refresh_reports = gr.Button("🔄 Refresh Submitted Reports")

#         matched_cache = []

#         def refresh_report_list():
#             df = load_reports()
#             return gr.update(choices=[f"{row['id']} - {row['report_name']}" for _, row in df.iterrows()])

#         def match_expenses(report_label, uploaded_pdf):
#             nonlocal matched_cache
#             if not report_label or not uploaded_pdf:
#                 return [], [], "Please select a report and upload a PDF."

#             report_id = int(report_label.split(" - ")[0])
#             df = load_reports()
#             report_row = df[df['id'] == report_id].iloc[0]
#             receipt_ids = [int(x.strip()) for x in report_row["receipt_ids"].split(",") if x.strip().isdigit()]
#             receipts_df = load_receipts(receipt_ids)
#             statement_df = extract_statement_data(uploaded_pdf)

#             all_match_rows = []
#             full_field_table = []
#             matched_cache = []

#             for i, stmt in statement_df.iterrows():
#                 amount_matches = receipts_df[receipts_df["amount"].apply(lambda x: round(float(str(x).replace(',', '.')), 2)) == round(stmt["bank_amount"], 2)]
#                 if amount_matches.empty:
#                     all_match_rows.append(["no match", "❌ No match found", "Please verify manually"])
#                     dummy = {"merchant_name": "—", "amount": "—", "date": "—", "time": "—", "currency": "—", "payment_method": "—"}
#                     fields = compare_fields(stmt, dummy)
#                     for row in fields:
#                         full_field_table.append([f"Row {i} - —"] + row)
#                     continue

#                 r = amount_matches.iloc[0]
#                 fields = compare_fields(stmt, r)
#                 match_info = f"✅ Matched: {r['receipt_name']} (Row {i})"
#                 comment = r.get('merchant_name', '')
#                 all_match_rows.append(["match", match_info, comment])
#                 for row in fields:
#                     full_field_table.append([f"Row {i} - {r.get('receipt_name', '—')}"] + row)

#                 matched_cache.append({
#                     "fields": fields,
#                     "receipt_name": r['receipt_name']
#                 })

#             return all_match_rows, full_field_table, "Matching completed. Click Submit to finalize."

#         def submit_handler(report_label):
#             if not report_label:
#                 return "❌ No report selected."
#             report_id = int(report_label.split(" - ")[0])
#             return submit_all_matches(report_id, matched_cache)

#         def reload_report_table():
#             df = load_reports()
#             return [[row["id"], row["report_name"], row["status"]] for _, row in df.iterrows()]

#         refresh_btn.click(fn=refresh_report_list, outputs=report_dropdown)
#         match_btn.click(fn=match_expenses, inputs=[report_dropdown, statement_pdf], outputs=[match_table, field_table, notes])
#         submit_btn.click(fn=submit_handler, inputs=[report_dropdown], outputs=notes)
#         refresh_reports.click(fn=reload_report_table, outputs=report_table)

#         # Include Rejected Tab
#         rejected_review_tab()

#     return tab

# import gradio as gr
# import sqlite3
# import pandas as pd
# import fitz  # PyMuPDF
# import re

# DB_FILE = "receipts.db"

# # ---------------- PDF Extraction ---------------- #
# def extract_statement_data(pdf_file):
#     doc = fitz.open(pdf_file.name)
#     text = ""
#     for page in doc:
#         text += page.get_text()
#     text = re.sub(r'\n+', '\n', text)
#     text = re.sub(r'(?<=\d)\s+(?=\d)', '', text)

#     pattern = re.compile(r"(\d{2}-\d{2}-\d{4}).*?EUR.*?(\d{1,3}(?:[.,]\d{2}))", re.DOTALL)
#     rows = []
#     for match in pattern.findall(text):
#         date, amount = match
#         amount = amount.replace(',', '.')
#         rows.append({
#             "bank_date": date.strip(),
#             "bank_amount": float(amount),
#             "currency": "EUR",
#             "merchant_name": "MACOLA RESTORAN LINIJA",
#             "payment_method": "Visa",
#             "bank_time": ""
#         })
#     return pd.DataFrame(rows)

# # ---------------- Load Data ---------------- #
# def load_reports():
#     conn = sqlite3.connect(DB_FILE)
#     df = pd.read_sql_query("SELECT id, report_name, status, receipt_ids FROM reports", conn)
#     conn.close()
#     return df

# def load_receipts(receipt_ids):
#     conn = sqlite3.connect(DB_FILE)
#     placeholders = ",".join(["?"] * len(receipt_ids))
#     df = pd.read_sql_query(f"SELECT * FROM receipts WHERE id IN ({placeholders})", conn, params=receipt_ids)
#     conn.close()
#     return df

# # ---------------- Matching Logic ---------------- #
# def compare_fields(bank, receipt):
#     def status(b, r, label):
#         if not b or not r:
#             return "❌"
#         if label == "Amount":
#             try:
#                 return "✅" if round(float(b), 2) == round(float(r), 2) else "❌"
#             except:
#                 return "❌"
#         elif label == "Date":
#             try:
#                 return "✅" if pd.to_datetime(b, dayfirst=True) == pd.to_datetime(r, dayfirst=True) else "❌"
#             except:
#                 return "⚠️"
#         elif label == "Merchant Name":
#             return "✅" if b.lower() == r.lower() else "⚠️"
#         else:
#             return "✅" if str(b).strip().lower() == str(r).strip().lower() else "❌"

#     return [
#         ["Merchant Name", bank["merchant_name"], receipt.get("merchant_name", ""), status(bank["merchant_name"], receipt.get("merchant_name", ""), "Merchant Name")],
#         ["Amount", bank["bank_amount"], receipt.get("amount", ""), status(bank["bank_amount"], receipt.get("amount", ""), "Amount")],
#         ["Date", bank["bank_date"], receipt.get("date", ""), status(bank["bank_date"], receipt.get("date", ""), "Date")],
#         ["Time", bank.get("bank_time", ""), receipt.get("time", ""), status(bank.get("bank_time", ""), receipt.get("time", ""), "Time")],
#         ["Currency", bank["currency"], receipt.get("currency", ""), status(bank["currency"], receipt.get("currency", ""), "Currency")],
#         ["Payment Method", bank["payment_method"], receipt.get("payment_method", ""), status(bank["payment_method"], receipt.get("payment_method", ""), "Payment Method")]
#     ]

# # ---------------- Save Logic ---------------- #
# def submit_all_matches(report_id, match_records):
#     if not match_records:
#         return "❌ No matched receipts to submit."

#     conn = sqlite3.connect(DB_FILE)
#     cursor = conn.cursor()

#     for rec in match_records:
#         fields = rec["fields"]
#         cursor.execute("""
#             INSERT INTO matched_reports (
#                 matched_name, report_id, bank_date, bank_amount, currency,
#                 payment_method, merchant_name, receipt_date, receipt_amount,
#                 receipt_name, review_status, auditor_comment, status
#             ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
#         """, (
#             rec["receipt_name"],
#             report_id,
#             fields[2][1], float(fields[1][1]), fields[4][1],
#             fields[5][1], fields[0][1], fields[2][2], float(fields[1][2]),
#             fields[0][2], "", "", "Submitted for Audit"
#         ))

#     cursor.execute("UPDATE reports SET status = 'Submitted for Audit' WHERE id = ?", (report_id,))
#     conn.commit()
#     conn.close()
#     return f"📤 {len(match_records)} matched receipts submitted to Auditor."

# # ---------------- Accountant Tab ---------------- #
# def accountant_tab():
#     with gr.Blocks() as tab:
#         gr.Markdown("## 🧾 Bank Statement Matching (Field-Level Comparison)")

#         with gr.Row():
#             report_dropdown = gr.Dropdown(label="Select Report", choices=[])
#             refresh_btn = gr.Button("🔄 Refresh Reports")

#         statement_file = gr.File(label="Upload Bank Statement", file_types=[".pdf"])
#         match_btn = gr.Button("⚖️ Match Expenses")
#         match_table = gr.Dataframe(headers=["Match", "Status", "Comment"], interactive=False)
#         field_table = gr.Dataframe(headers=["Row", "Field", "Bank", "Receipt", "Match"], interactive=False)
#         submit_btn = gr.Button("📤 Submit to Auditor")
#         notes = gr.Textbox(label="Status", interactive=False)

#         matched_cache = []

#         def refresh_report_choices():
#             df = load_reports()
#             return gr.update(choices=[f"{row['id']} - {row['report_name']}" for _, row in df.iterrows()])

#         def match_expenses(report_label, pdf):
#             nonlocal matched_cache
#             if not report_label or not pdf:
#                 return [], [], "❌ Please select a report and upload a PDF."
#             report_id = int(report_label.split(" - ")[0])
#             reports = load_reports()
#             row = reports[reports["id"] == report_id].iloc[0]
#             receipt_ids = [int(x.strip()) for x in row["receipt_ids"].split(",") if x.strip().isdigit()]
#             receipts = load_receipts(receipt_ids)
#             statement = extract_statement_data(pdf)

#             all_rows = []
#             field_rows = []
#             matched_cache = []

#             for i, stmt in statement.iterrows():
#                 matches = receipts[receipts["amount"].astype(float).round(2) == stmt["bank_amount"]]
#                 if matches.empty:
#                     dummy = {"merchant_name": "", "amount": "", "date": "", "time": "", "currency": "", "payment_method": ""}
#                     fields = compare_fields(stmt, dummy)
#                     for f in fields:
#                         field_rows.append([f"Row {i}", *f])
#                     all_rows.append(["❌", "No match found", "—"])
#                     continue

#                 best = matches.iloc[0]
#                 fields = compare_fields(stmt, best)
#                 for f in fields:
#                     field_rows.append([f"Row {i}", *f])
#                 all_rows.append(["✅", f"Matched: {best['receipt_name']}", best['merchant_name']])
#                 matched_cache.append({"fields": fields, "receipt_name": best["receipt_name"]})

#             return all_rows, field_rows, "✅ Matching completed. You may now submit."

#         def submit_matched(report_label):
#             if not report_label:
#                 return "❌ No report selected."
#             report_id = int(report_label.split(" - ")[0])
#             return submit_all_matches(report_id, matched_cache)

#         refresh_btn.click(fn=refresh_report_choices, outputs=report_dropdown)
#         match_btn.click(fn=match_expenses, inputs=[report_dropdown, statement_file], outputs=[match_table, field_table, notes])
#         submit_btn.click(fn=submit_matched, inputs=report_dropdown, outputs=notes)

#         rejected_review_tab()

#     return tab

# # ---------------- Rejected Reports Tab ---------------- #
# def rejected_review_tab():
#     with gr.TabItem("🔁 Rejected Reports Review"):
#         with gr.Row():
#             rejected_dropdown = gr.Dropdown(label="Select Rejected Report", choices=[])
#             refresh_rejected_btn = gr.Button("🔄 Refresh")

#         rejected_table = gr.HTML(label="Rejected Lines - Field Comparison")
#         resubmit_btn = gr.Button("📤 Resubmit Report")
#         status_text = gr.Textbox(label="Status", interactive=False)

#         def get_rejected_reports():
#             conn = sqlite3.connect(DB_FILE)
#             df = pd.read_sql_query("""
#                 SELECT r.id AS report_id, r.report_name
#                 FROM matched_reports m
#                 JOIN reports r ON m.report_id = r.id
#                 WHERE COALESCE(LOWER(TRIM(m.review_status)), '') != 'Approved'
#                 GROUP BY r.id, r.report_name
#             """, conn)
#             conn.close()

#             choices = [f"{row['report_id']} - {row['report_name']}" for _, row in df.iterrows()]
#             return gr.update(choices=choices, value=choices[0] if choices else None)

#         def load_rejected_lines(report_id):
#             if not report_id:
#                 return "<p>❌ Please select a report.</p>"

#             report_id = int(report_id.split(" - ")[0])
#             conn = sqlite3.connect(DB_FILE)
            
#             df = pd.read_sql_query("""
#                 SELECT rowid, receipt_name, matched_name, bank_date, bank_amount, currency, payment_method, merchant_name, receipt_date, receipt_amount, auditor_comment
#                 FROM matched_reports
#                 WHERE report_id = ?
#                     AND COALESCE(LOWER(TRIM(review_status)), '') IN ('rejected', 'clarification required')
#             """, conn, params=(report_id,))

#             conn.close()

#             if df.empty:
#                 return "<p>❌ No rejected or clarification-needed lines for this report.</p>"

#             html = "<table border='1' style='border-collapse:collapse; width:100%'>"
#             html += "<tr><th>Line</th><th>Field</th><th>Bank Statement</th><th>Receipt</th><th>Status</th><th>Auditor Comment</th></tr>"

#             for idx, row in df.iterrows():
#                 bank_fields = {
#                     "merchant_name": row["merchant_name"],
#                     "bank_amount": row["bank_amount"],
#                     "bank_date": row["bank_date"],
#                     "currency": row["currency"],
#                     "payment_method": row["payment_method"],
#                     "bank_time": ""
#                 }

#                 receipt_fields = {
#                     "merchant_name": row["matched_name"] or "—",
#                     "amount": row["receipt_amount"],
#                     "date": row["receipt_date"],
#                     "currency": row["currency"],
#                     "payment_method": row["payment_method"],
#                     "time": ""
#                 }

#                 field_rows = compare_fields(bank_fields, receipt_fields)
#                 for fr in field_rows:
#                     html += f"<tr><td>Line {idx+1}</td><td>{fr[0]}</td><td>{fr[1]}</td><td>{fr[2]}</td><td>{fr[3]}</td><td>{row['auditor_comment'] or '—'}</td></tr>"

#             html += "</table>"
#             return html

#         def resubmit_report(report_id):
#             if not report_id:
#                 return "❌ Please select a report."
#             report_id = int(report_id.split(" - ")[0])

#             conn = sqlite3.connect(DB_FILE)
#             cursor = conn.cursor()

#             cursor.execute("""
#                 UPDATE matched_reports
#                 SET status = 'Re-submitted',
#                     review_status = 'Re-submitted',
#                     auditor_comment = ''
#                 WHERE report_id = ?
#                     AND COALESCE(LOWER(TRIM(review_status)), '') IN ('rejected', 'clarification required')
#             """, (report_id,))

#             cursor.execute("""
#                 UPDATE reports
#                 SET status = 'Re-submitted'
#                 WHERE id = ?
#             """, (report_id,))

#             conn.commit()
#             conn.close()
#             return f"✅ Report {report_id} re-submitted to Auditor."

#         refresh_rejected_btn.click(fn=get_rejected_reports, outputs=rejected_dropdown)
#         rejected_dropdown.change(fn=load_rejected_lines, inputs=rejected_dropdown, outputs=rejected_table)
#         resubmit_btn.click(fn=resubmit_report, inputs=rejected_dropdown, outputs=status_text)

# accountant_interface.py
# accountant_interface.py

import gradio as gr
import sqlite3
import pandas as pd
import fitz  # PyMuPDF
import re
import os

DB_FILE = "receipts.db"
RECEIPT_FOLDER = "receipts"

def extract_statement_data(pdf_file):
    doc = fitz.open(pdf_file.name)
    text = ""
    for page in doc:
        text += page.get_text()
    text = re.sub(r'\n+', '\n', text)
    text = re.sub(r'(?<=\d)\s+(?=\d)', '', text)

    pattern = re.compile(r"(\d{2}-\d{2}-\d{4}).*?EUR.*?(\d{1,3}(?:[.,]\d{2}))", re.DOTALL)
    rows = []
    for match in pattern.findall(text):
        date, amount = match
        amount = amount.replace(',', '.')
        rows.append({
            "bank_date": date.strip(),
            "bank_amount": float(amount),
            "currency": "EUR",
            "merchant_name": "MACOLA RESTORAN LINIJA",
            "payment_method": "Visa",
            "bank_time": ""
        })
    return pd.DataFrame(rows)

def load_reports():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT id, report_name, status, receipt_ids FROM reports", conn)
    conn.close()
    return df

def load_receipts(receipt_ids):
    conn = sqlite3.connect(DB_FILE)
    placeholders = ",".join(["?"] * len(receipt_ids))
    df = pd.read_sql_query(f"SELECT * FROM receipts WHERE id IN ({placeholders})", conn, params=receipt_ids)
    conn.close()
    return df

def get_receipt_dropdown():
    return [f for f in os.listdir(RECEIPT_FOLDER) if f.lower().endswith((".png", ".jpg", ".jpeg"))]

def compare_fields(bank, receipt):
    def status(b, r, label):
        if not b or not r:
            return "❌"
        if label == "Amount":
            try:
                return "✅" if round(float(b), 2) == round(float(r), 2) else "❌"
            except:
                return "❌"
        elif label == "Date":
            try:
                return "✅" if pd.to_datetime(b, dayfirst=True) == pd.to_datetime(r, dayfirst=True) else "❌"
            except:
                return "⚠️"
        elif label == "Merchant Name":
            return "✅" if b.lower() == r.lower() else "⚠️"
        else:
            return "✅" if str(b).strip().lower() == str(r).strip().lower() else "❌"

    return [
        ["Merchant Name", bank["merchant_name"], receipt.get("merchant_name", ""), status(bank["merchant_name"], receipt.get("merchant_name", ""), "Merchant Name")],
        ["Amount", bank["bank_amount"], receipt.get("amount", ""), status(bank["bank_amount"], receipt.get("amount", ""), "Amount")],
        ["Date", bank["bank_date"], receipt.get("date", ""), status(bank["bank_date"], receipt.get("date", ""), "Date")],
        ["Time", bank.get("bank_time", ""), receipt.get("time", ""), status(bank.get("bank_time", ""), receipt.get("time", ""), "Time")],
        ["Currency", bank["currency"], receipt.get("currency", ""), status(bank["currency"], receipt.get("currency", ""), "Currency")],
        ["Payment Method", bank["payment_method"], receipt.get("payment_method", ""), status(bank["payment_method"], receipt.get("payment_method", ""), "Payment Method")]
    ]

def accountant_tab():
    with gr.Blocks() as tab:
        gr.Markdown("## 🧾 Bank Statement Matching + Rejected Report Review")

        with gr.Tab("📥 Statement Matching"):
            report_dropdown = gr.Dropdown(label="Select Report", choices=[])
            refresh_btn = gr.Button("🔄 Refresh Reports")

            statement_file = gr.File(label="Upload Bank Statement", file_types=[".pdf"])
            match_btn = gr.Button("⚖️ Match Expenses")
            match_table = gr.Dataframe(headers=["Match", "Status", "Comment"], interactive=False)
            field_table = gr.Dataframe(headers=["Row", "Field", "Bank", "Receipt", "Match"], interactive=False)
            comment_box = gr.Textbox(label="Internal Comment")
            submit_btn = gr.Button("📤 Submit to Auditor")
            notes = gr.Textbox(label="Status", interactive=False)

            matched_cache = []

            def refresh_report_choices():
                df = load_reports()
                return gr.update(choices=[f"{row['id']} - {row['report_name']}" for _, row in df.iterrows()])

            def match_expenses(report_label, pdf):
                nonlocal matched_cache
                if not report_label or not pdf:
                    return [], [], "❌ Please select a report and upload a PDF."
                report_id = int(report_label.split(" - ")[0])
                reports = load_reports()
                row = reports[reports["id"] == report_id].iloc[0]
                receipt_ids = [int(x.strip()) for x in row["receipt_ids"].split(",") if x.strip().isdigit()]
                receipts = load_receipts(receipt_ids)
                statement = extract_statement_data(pdf)

                all_rows = []
                field_rows = []
                matched_cache = []

                for i, stmt in statement.iterrows():
                    matches = receipts[receipts["amount"].astype(float).round(2) == stmt["bank_amount"]]
                    if matches.empty:
                        dummy = {"merchant_name": "", "amount": "", "date": "", "time": "", "currency": "", "payment_method": ""}
                        fields = compare_fields(stmt, dummy)
                        for f in fields:
                            field_rows.append([f"Row {i}", *f])
                        all_rows.append(["❌", "No match found", "—"])
                        continue

                    best = matches.iloc[0]
                    fields = compare_fields(stmt, best)
                    for f in fields:
                        field_rows.append([f"Row {i}", *f])
                    all_rows.append(["✅", f"Matched: {best['receipt_name']}", best['merchant_name']])
                    matched_cache.append({
                        "fields": fields,
                        "receipt_name": best["receipt_name"],
                        "comment": comment_box.value
                    })

                return all_rows, field_rows, "✅ Matching completed."

            def submit_all_matches(report_label):
                if not matched_cache:
                    return "❌ No matched data to submit."
                report_id = int(report_label.split(" - ")[0])
                conn = sqlite3.connect(DB_FILE)
                cursor = conn.cursor()

                for rec in matched_cache:
                    fields = rec["fields"]
                    cursor.execute("""
                        INSERT INTO matched_reports (
                            matched_name, report_id, bank_date, bank_amount, currency,
                            payment_method, merchant_name, receipt_date, receipt_amount,
                            receipt_name, review_status, auditor_comment, status
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        rec["receipt_name"],
                        report_id,
                        fields[2][1], float(fields[1][1]), fields[4][1],
                        fields[5][1], fields[0][1], fields[2][2], float(fields[1][2]),
                        fields[0][2], "", rec.get("comment", ""), "Submitted for Audit"
                    ))

                cursor.execute("UPDATE reports SET status = 'Submitted for Audit' WHERE id = ?", (report_id,))
                conn.commit()
                conn.close()
                return f"📤 {len(matched_cache)} receipts submitted."

            refresh_btn.click(fn=refresh_report_choices, outputs=report_dropdown)
            match_btn.click(fn=match_expenses, inputs=[report_dropdown, statement_file], outputs=[match_table, field_table, notes])
            submit_btn.click(fn=submit_all_matches, inputs=report_dropdown, outputs=notes)

        with gr.Tab("🔁 Rejected Reports Review"):
            rejected_dropdown = gr.Dropdown(label="Select Rejected Report", choices=[])
            refresh_rejected_btn = gr.Button("🔄 Refresh")

            rejected_table = gr.Dataframe(headers=["Line", "Field", "Bank", "Receipt", "Match", "Comment"], interactive=False)
            editable_fields = gr.Dataframe(label="Editable Receipt Fields", interactive=True, headers=[
                "Line ID", "Merchant Name", "Amount", "Date", "Currency", "Payment Method"
            ])

            receipt_dropdown = gr.Dropdown(label="Receipt Image Reference", choices=get_receipt_dropdown())
            receipt_image = gr.Image(label="Receipt Preview", visible=False)
            receipt_dropdown.change(fn=lambda f: gr.update(value=os.path.join(RECEIPT_FOLDER, f), visible=True) if f else gr.update(visible=False), inputs=receipt_dropdown, outputs=receipt_image)

            save_btn = gr.Button("💾 Save Changes")
            resubmit_btn = gr.Button("📤 Resubmit Report")
            status_text = gr.Textbox(label="Status", interactive=False)

            def get_rejected_reports():
                conn = sqlite3.connect(DB_FILE)
                df = pd.read_sql_query("""
                    SELECT r.id AS report_id, r.report_name
                    FROM matched_reports m
                    JOIN reports r ON m.report_id = r.id
                    WHERE LOWER(TRIM(m.review_status)) IN ('rejected', 'clarification required')
                    GROUP BY r.id, r.report_name
                """, conn)
                conn.close()
                choices = [f"{row['report_id']} - {row['report_name']}" for _, row in df.iterrows()]
                return gr.update(choices=choices)

            def load_rejected_lines(report_label):
                if not report_label:
                    return [], []
                report_id = int(report_label.split(" - ")[0])
                conn = sqlite3.connect(DB_FILE)
                df = pd.read_sql_query("""
                    SELECT * FROM matched_reports
                    WHERE report_id = ? AND LOWER(TRIM(review_status)) IN ('rejected', 'clarification required')
                """, conn, params=(report_id,))
                conn.close()
                html_rows = []
                edit_rows = []
                for i, row in df.iterrows():
                    bank_fields = {
                        "merchant_name": row["merchant_name"],
                        "bank_amount": row["bank_amount"],
                        "bank_date": row["bank_date"],
                        "currency": row["currency"],
                        "payment_method": row["payment_method"],
                        "bank_time": ""
                    }
                    receipt_fields = {
                        "merchant_name": row["matched_name"],
                        "amount": row["receipt_amount"],
                        "date": row["receipt_date"],
                        "currency": row["currency"],
                        "payment_method": row["payment_method"],
                        "time": ""
                    }
                    fields = compare_fields(bank_fields, receipt_fields)
                    for f in fields:
                        html_rows.append([f"Line {i+1}", *f, row['auditor_comment'] or '—'])
                    edit_rows.append([
                        row["id"],
                        row["matched_name"] or "",
                        row["receipt_amount"] or "",
                        row["receipt_date"] or "",
                        row["currency"] or "",
                        row["payment_method"] or ""
                    ])
                return html_rows, edit_rows
            
            def save_edits(rows):
                if rows is None or rows.empty:
                    return "❌ No edits to save."

                conn = sqlite3.connect(DB_FILE)
                cursor = conn.cursor()
                
                updated = 0
                for row in rows:
                    if len(row) < 6:
                        continue  # Skip incomplete rows
                    rec_id, merchant, amount, date, currency, payment = row[:6]
                    cursor.execute("""
                        UPDATE matched_reports
                        SET matched_name = ?, receipt_amount = ?, receipt_date = ?, 
                            currency = ?, payment_method = ?, review_status = 'corrected'
                        WHERE id = ?
                    """, (merchant, amount, date, currency, payment, rec_id))
                    updated += 1
                    
                conn.commit()
                conn.close()
                
                return f"✅ {updated} rows updated and saved."

            def resubmit_report(report_label):
                if not report_label:
                    return "❌ Please select a report."
                report_id = int(report_label.split(" - ")[0])
                conn = sqlite3.connect(DB_FILE)
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE matched_reports
                    SET status = 'Re-submitted', review_status = 'Re-submitted', auditor_comment = ''
                    WHERE report_id = ? AND LOWER(TRIM(review_status)) IN ('rejected', 'clarification required', 'corrected')
                """, (report_id,))
                cursor.execute("UPDATE reports SET status = 'Re-submitted' WHERE id = ?", (report_id,))
                conn.commit()
                conn.close()
                return f"✅ Report {report_id} re-submitted."

            refresh_rejected_btn.click(fn=get_rejected_reports, outputs=rejected_dropdown)
            rejected_dropdown.change(fn=load_rejected_lines, inputs=rejected_dropdown, outputs=[rejected_table, editable_fields])
            save_btn.click(fn=save_edits, inputs=editable_fields, outputs=status_text)
            resubmit_btn.click(fn=resubmit_report, inputs=rejected_dropdown, outputs=status_text)